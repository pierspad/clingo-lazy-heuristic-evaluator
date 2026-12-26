# Public source distribution

The repository contains source code, benchmark data, figures and thesis sources.
Signed title pages, submitted thesis PDFs, slide exports, student presentation examples, personal acknowledgements, temporary document renders and machine-specific generated files are intentionally kept outside version control.

The thesis sources use the unsigned title page. The optional `build_pdfa.sh` submission workflow requires a private `frontespizio_firmato.pdf`, which must remain local. Generated PDFs are ignored by Git.

For HPC synchronization, configure `HPC_REMOTE` with your own SSH destination (`user@host`). Never commit SSH credentials or personal connection settings.
