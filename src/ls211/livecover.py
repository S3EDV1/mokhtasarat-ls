"""Render the shared LS212 cover template with selectable text and vector shapes."""
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

import pymupdf as f


def render(template):
    template = Path(template).resolve()
    chrome = os.environ.get('CHROME') or shutil.which('google-chrome') or shutil.which('chromium')
    if not chrome:
        raise RuntimeError('Install Google Chrome or set CHROME to the browser binary')
    with TemporaryDirectory(prefix='ls211-cover-') as tmp:
        pdf = Path(tmp) / 'cover.pdf'
        run = subprocess.run([
            chrome, '--headless', '--no-sandbox', '--disable-dev-shm-usage',
            '--no-pdf-header-footer', f'--user-data-dir={tmp}/profile',
            f'--print-to-pdf={pdf}', template.as_uri(),
        ], text=True, capture_output=True, timeout=45)
        if run.returncode or not pdf.exists():
            raise RuntimeError(f'Cover rendering failed: {run.stderr}')
        return pdf.read_bytes()


def build(output):
    template = Path(__file__).resolve().with_name('cover.html')
    with f.open('pdf', render(template)) as source:
        if len(source) != 1 or len(source[0].get_images()) != 1:
            raise ValueError('Expected one cover page containing the institute logo')
        output.insert_pdf(source)
