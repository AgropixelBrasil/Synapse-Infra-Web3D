# Archive conversion CLI

This portable entry point reproduces selected downstream processing steps without the Metashape runtime. Use Python 3.9+ with NumPy and Pillow. No source path, drive letter or survey data is embedded in the code.

Install the dependencies into an isolated environment:

    python -m pip install -r requirements.txt

Examples (supply your own authorized data):

    python convert.py overview --name school --model-zip model.zip --chunk-zip chunk.zip --output output --cell 0.6
    python convert.py texture --name school --model-zip model.zip --chunk-zip chunk.zip --output output --tile-size 120 --max-faces 400000 --texture-size 4096
    python convert.py las --name school --las survey.las --output output --stride 1

Supported input is the inspected Metashape archive layout: model.zip containing mesh.ply with binary little-endian float32 XYZ, uint8 RGB, float32 confidence, triangular int32 face indices, optional per-corner float32 UV and optional texture page number; chunk.zip with rotation, translation and scale in doc.xml. Texture mode additionally requires texture entries in model.zip/doc.xml and their TIFF images. LAS mode supports uncompressed point format 2, using its source projected coordinates as metric. It does not convert arbitrary LAS CRS or LAZ. Unrecognized layouts are not claimed to be supported. A unique output directory/site name is required.

The overview mode uses sparse vertex clustering and may require considerable memory on very large source meshes; it is not the specialized Intelli sector selection pipeline. Texture mode partitions the original triangles, preserves per-corner UVs and JPEG-encodes atlas images. LAS mode preserves all records at stride 1. Local coordinate treatment is approximate and display-centered. Cell size is not a survey accuracy metric.

Outputs are GLB and JSON metadata, plus detail manifests and external JPEG atlases where applicable. These are downstream data assets; connect them to the viewer using its asset paths and manifest convention. No original archive is modified.

Real-data validation used the Dercy LAS and Dada mesh and atlas on the existing Windows/QGIS Python environment. See converter_validation.json at repository root for byte-level comparison. A clean-environment or Linux/macOS test remains pending.
