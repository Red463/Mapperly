# Building Mapperly and Mapperly HD Maps

Run python tools/package.py for the standalone core. The optional HD pack has its own TOC and requires Mapperly.

Run python tools/package_hd.py art with the approved Forever-Zone-Maps-AI-2x-Surroundings artwork. Set MAPPERLY_HD_SOURCE to its directory when it is outside the standard local artwork folder. The builder reads every manifest and checks every TGA before and after packaging.

From a clean clone without the artwork directory, download the standalone HD Maps ZIP from GitHub Releases and run python tools/package_hd.py art --from-pack PATH_TO_ZIP. This uses the committed geometry and hashes in Mapperly_HDMaps/manifests. The texture bytes stay in the release asset. Both builders write to dist.

For manual CurseForge uploads, set Mapperly - A better Map as a required dependency of the HD Maps project. Its .pkgmeta contains the same relationship for automated packaging. See [player instructions](HD-Maps.md) for client checks.
