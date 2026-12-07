#!/usr/bin/env python3
"""Select physical PDF pages with Poppler; preserve their vector content."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def parse_pages(spec, total):
    pages = []
    for item in re.split(r'[\s,]+', spec.strip()):
        if not item:
            continue
        match = re.fullmatch(r'(\d+|end)(?:-(\d+|end))?', item)
        if not match:
            raise ValueError(f'Indice non valido: {item!r}')
        first = total if match[1] == 'end' else int(match[1])
        last = first if match[2] is None else total if match[2] == 'end' else int(match[2])
        if not 1 <= first <= last <= total:
            raise ValueError(f'Intervallo fuori limite: {item}; il PDF ha {total} pagine')
        pages.extend(range(first, last + 1))
    if not pages:
        raise ValueError('Nessuna pagina selezionata')
    return pages


def main():
    parser = argparse.ArgumentParser(description='Estrae pagine PDF usando numeri fisici (da 1), intervalli e virgole.')
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument('--pages', help='Esempio: 1-9,12,15-end; conserva l’ordine indicato')
    selection.add_argument('--index', type=Path, help='File con lo stesso indice; sono ammessi commenti #')
    args = parser.parse_args()
    try:
        for tool in ('pdfinfo', 'pdfseparate', 'pdfunite'):
            if not shutil.which(tool):
                raise ValueError(f'Manca {tool}: installare poppler-utils')
        if args.input.resolve() == args.output.resolve():
            raise ValueError('Input e output devono essere diversi')
        info = subprocess.check_output(['pdfinfo', str(args.input.resolve())], text=True)
        total = int(re.search(r'^Pages:\s+(\d+)', info, re.M)[1])
        spec = args.pages
        if args.index:
            spec = '\n'.join(line.split('#', 1)[0] for line in args.index.read_text().splitlines())
        pages = parse_pages(spec, total)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='pdf-pages-', dir=args.output.parent) as tmp:
            directory = Path(tmp)
            subprocess.run(['pdfseparate', str(args.input.resolve()), str(directory/'page-%d.pdf')], check=True)
            selected = [str(directory/f'page-{page}.pdf') for page in pages]
            result = directory/'selected.pdf'
            subprocess.run(['pdfunite', *selected, str(result)], check=True)
            result.replace(args.output)
        print(f'{args.output}: {len(pages)} pagine selezionate su {total}')
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'Errore: {error}\n')


if __name__ == '__main__':
    main()
