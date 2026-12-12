# Attribution and acquisition

Lujing Zhang, Daniel Hsu and Sivaraman Balakrishnan. *ShakyPrepend: A Multi-Group Learner with Improved Sample Complexity*, arXiv:2603.07319v1. Paper: https://arxiv.org/abs/2603.07319v1. Released source: https://github.com/lujingz/shaky_prepend at e9d35e356f46bff950bc756398015e55376558cd. No standalone license was found at that source pin, so original source and figures are acquired locally and are not vendored. The application, independent validator and numerical review are independently authored. No affiliation or endorsement is implied.

The UCI datasets are CC BY 4.0; acquisition URLs, creator names and exact original file hashes are in DATA_MANIFEST.json:

- Concrete Compressive Strength: I-Cheng Yeh (1998), https://doi.org/10.24432/C5PK67.
- Energy Efficiency: Athanasios Tsanas and Angeliki Xifara (2012), https://doi.org/10.24432/C51307. We use heating load.
- Airfoil Self-Noise: Brooks, Pope and Marcolini (1989), https://doi.org/10.24432/C5VW2C.
- Yacht Hydrodynamics: Gerritsma, Onnink and Versluis (1981), https://doi.org/10.24432/C5XG7R.

Numerical dataset values are included in saved run records to make the finite study auditable. They are transformed by training-only normalization and clipping as documented; original measurements remain in those same records. Python, NumPy, pandas and matplotlib are installed from standard packages rather than vendored.
