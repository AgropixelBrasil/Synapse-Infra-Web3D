# Synapse Infra | Web3D Reality Capture

**Archive-first UAV photogrammetry, architectural documentation and interactive 3D dissemination**

Marcel Innocentini · Agropixel · [ORCID 0009-0006-2409-0946](https://orcid.org/0009-0006-2409-0946)

**Version 0.6.1 | Zenodo DOI:** [10.5281/zenodo.25252196](https://doi.org/10.5281/zenodo.25252196) — published 15 December 2026.

[Zenodo record](https://zenodo.org/records/25252196) | [All versions DOI: 10.5281/zenodo.25252195](https://doi.org/10.5281/zenodo.25252195).

**Live Web3D demonstration:** [infra.agropixel.com.br](https://infra.agropixel.com.br/) — public HTTPS deployment, 16 December 2026.

Synapse Infra demonstrates a workflow for recovering archived PLY meshes, LAS point records, coordinate transformations and photographic UV textures, then converting them to browser-ready glTF/GLB assets without rerunning the original photogrammetric reconstruction or requiring the Metashape runtime.

## Validated results

| Metric | Result |
|---|---:|
| Historical case studies (2024–2025) | 5 |
| Original mesh triangles | 163,223,908 |
| Original LAS records retained | 2,513,548 |
| Original textured school triangles retained | 11,815,862 |
| GLB assets in the local distribution | 84 |
| Lossless GZIP transfer reduction | 41.6% |
| Real-data converter regression | 34/34 byte-identical assets |
| Local Chrome overview tests | 5/5 sites |
| Recorded JavaScript exceptions | 0 |

## Explore the five case studies

- [EMEF Dercy](https://infra.agropixel.com.br/?site=dercy)
- [EMEB José Luiz Parreira (Dada)](https://infra.agropixel.com.br/?site=emeb)
- [IVAS](https://infra.agropixel.com.br/?site=ivas)
- [Grupo Intelli](https://infra.agropixel.com.br/?site=intelli)
- [CONAB — UA Uberaba](https://infra.agropixel.com.br/?site=uaube)
- [Technical case-study catalog](https://infra.agropixel.com.br/documentation/index.html)

## Documentation

- [Technical note](TECHNICAL_NOTE.md)
- [Case-study catalog](catalog.json)
- [Browser and compression validation](validation_summary.json)
- [Public HTTPS deployment and external browser validation (16 Dec 2026)](deployment_validation.json)
- [34-asset converter regression report](converter_validation.json)
- [Conversion CLI and usage instructions](converter/README.md)
- [Web3D viewer source](viewer/)
- [Example spatial-sector manifests](examples/manifests/)
- [Citation metadata](CITATION.cff)

## Quick start

Use Python 3.9 or later and install the dependencies in an isolated environment:

```sh
cd converter
python -m pip install -r requirements.txt
python convert.py --help
```

The conversion CLI accepts the inspected binary PLY archive layout and uncompressed LAS point format 2. See the converter README for example commands, supported inputs and limitations. The viewer requires compatible model GLBs, manifests, JPEG atlases and the brand asset; the code-only repository is not a self-contained demonstration.

**Research keywords:** UAV photogrammetry, reality capture, Web3D, glTF, point clouds, mesh processing, texture mapping, digital preservation, reproducible research, architectural documentation.

## Scope and availability

The five historical surveys cover educational and institutional architecture, industrial reality capture and grain-storage infrastructure. They illustrate methods transferable to cultural heritage digitization; they are not claimed to be designated heritage sites.

This repository contains the research documentation, actual viewer source with its pinned Three.js dependency, and parameterized conversion code. The original survey archives, model GLBs, photographic atlases and institutional brand assets are excluded. The full interactive demonstration is hosted separately at https://infra.agropixel.com.br/; all 198 deployment files were SHA-256 verified on the server, including 84 GLB assets and their compressed counterparts. The scientific technical note and portfolio were published on Zenodo on 15 December 2026, version 0.6.1.

The converter's real-data regression used an existing Windows/QGIS Python environment. Cross-platform and independent clean-environment testing remain pending. Clustering cell size is not survey accuracy or GSD. Sector selection is manual, not automatic distance-based LOD; industrial detail coverage is partial.

The scientific technical note and author-owned portfolio materials are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original Synapse Infra software remains all rights reserved; no general software reuse license is granted. Third-party dependencies retain their respective licenses. See [documentation licensing](LICENSE-DOCUMENTATION.md) and the technical note for methods and limitations.
