"""Tk update controls. Network and archive work run outside Tk's event loop."""
import os
from queue import Empty, Queue
import shutil
import sys
from threading import Thread
from tkinter import messagebox, ttk
import webbrowser

from . import updater


TITLE = 'Mises à jour'
LABEL = 'Rechercher des mises à jour'


class UpdateButton(ttk.Button):
    def __init__(self, parent, root, *, restart, import_busy):
        super().__init__(parent, text=LABEL, style='Update.TButton', command=lambda: self.check(manual=True))
        self.root = root
        self.restart = restart
        self.import_busy = import_busy
        self.callback = None
        self.installing = False

    def check(self, *, manual=False):
        if self.instate(['disabled']):
            return
        self.run('Vérification des mises à jour…', lambda: updater.check_release(updater.installed_tag()),
                 lambda release, error: self.checked(release, error, manual))

    def run(self, label, work, finished):
        self.configure(text=label)
        self.state(['disabled'])
        result = Queue()

        def worker():
            try:
                result.put((work(), None))
            except Exception as error:
                result.put((None, error))

        def poll():
            self.callback = None
            try:
                value, error = result.get_nowait()
            except Empty:
                self.callback = self.root.after(100, poll)
                return
            finished(value, error)

        Thread(target=worker, daemon=True).start()
        self.callback = self.root.after(100, poll)

    def reset(self):
        self.installing = False
        self.configure(text=LABEL)
        self.state(['!disabled'])

    def checked(self, release, error, manual):
        if error:
            detail = str(error) if isinstance(error, updater.UpdateError) else 'GitHub est inaccessible pour le moment.'
            messagebox.showwarning(TITLE, f'Impossible de vérifier les mises à jour. {detail}\n'
                                   'Vous pouvez continuer à utiliser la carte.', parent=self.root)
        elif release is None:
            if manual:
                messagebox.showinfo(TITLE, 'Votre version est à jour.', parent=self.root)
        else:
            executable = updater.portable_executable()
            if executable is None:
                if messagebox.askyesno(TITLE, f'La version {release.tag} est disponible.\n'
                                       'Ouvrir la page de téléchargement ?', parent=self.root):
                    webbrowser.open(updater.RELEASE_PAGE)
            elif messagebox.askyesno(TITLE, f'La version {release.tag} est disponible.\n'
                                      'La télécharger et redémarrer la carte pour l’installer ?', parent=self.root):
                self.installing = True
                self.run('Téléchargement de la mise à jour…', lambda: updater.prepare_update(release, executable),
                         lambda stage, failure: self.prepared(stage, executable, failure))
                return
        self.reset()

    def prepared(self, stage, executable, error):
        self.callback = None
        if error is None and (self.import_busy() or self.root.grab_current()):
            self.configure(text='Mise à jour prête à installer')
            self.callback = self.root.after(200, lambda: self.prepared(stage, executable, None))
            return
        if error is None:
            try:
                updater.launch_installer(stage, executable, pid=os.getpid(), arguments=sys.argv[1:])
            except (OSError, ValueError, KeyError) as failure:
                shutil.rmtree(stage, ignore_errors=True)
                error = failure
        self.reset()
        if error is None:
            self.restart()
        else:
            detail = str(error) if isinstance(error, updater.UpdateError) else (
                'Vérifiez la connexion et les droits d’écriture dans le dossier de l’application.')
            messagebox.showerror(TITLE, f'La mise à jour a échoué. {detail}\n'
                                 'Vous pouvez continuer avec votre version actuelle.', parent=self.root)

    def cancel_check(self):
        if self.callback is not None:
            self.root.after_cancel(self.callback)
            self.callback = None
