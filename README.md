# Synapse Infra | Web3D Reality Capture

**Archive-first UAV photogrammetry, architectural documentation and interactive 3D dissemination**

Marcel Innocentini · Agropixel · [ORCID 0009-0006-2409-0946](https://orcid.org/0009-0006-2409-0946)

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

## Documentation

- [Technical note](TECHNICAL_NOTE.md)
- [Case-study catalog](catalog.json)
- [Browser and compression validation](validation_summary.json)

## Scope and availability

The five historical surveys cover educational and institutional architecture, industrial reality capture and grain-storage infrastructure. They illustrate methods transferable to cultural heritage digitization; they are not claimed to be designated heritage sites.

This repository contains research documentation and is being populated with the viewer and parameterized conversion code. The original survey archives, model GLBs, photographic atlases and institutional brand assets are excluded. The full interactive demonstration is a separate distribution; public hosting and a Zenodo DOI are pending.

The converter's real-data regression used an existing Windows/QGIS Python environment. Cross-platform and independent clean-environment testing remain pending. Clustering cell size is not survey accuracy or GSD. Sector selection is manual, not automatic distance-based LOD; industrial detail coverage is partial.

No project-wide software license has been assigned. Third-party dependencies retain their respective licenses. See the technical note for methods and limitations.
