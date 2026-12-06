"""Launch locally: python -m map_oot_rando [metadata.json]."""
import argparse
import json
import os
import tkinter as tk
from tkinter import messagebox
from .gui import MapApplication
from .model import load_metadata


def main():
    parser = argparse.ArgumentParser(description='Carte locale pour Ocarina of Time Remake')
    parser.add_argument('metadata', nargs='?', help='Métadonnées de carte v1')
    args = parser.parse_args()
    document = None
    if args.metadata:
        try:
            with open(args.metadata, encoding='utf-8') as stream:
                document = json.load(stream)
            load_metadata(document)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            parser.error(str(error))
    root = tk.Tk()
    app = MapApplication(root, document)
    update_failure = os.environ.pop('MAP_OOT_UPDATE_FAILURE', None)
    if update_failure:
        root.after_idle(lambda: messagebox.showwarning(
            'Mises à jour', f'La mise à jour a échoué. La version précédente a été restaurée.\n{update_failure}',
            parent=root))
    else:
        root.after_idle(app.updates.check)
    root.mainloop()


if __name__ == '__main__':
    main()
