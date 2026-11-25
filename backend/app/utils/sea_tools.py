import os

_TARGET_FILES_CACHE: dict[str, list[str]] = {}

TC_CUTOFF   = 0.29
GEV_BIN_WIDTH = 0.25


def gev_paths(data_folder: str) -> tuple[str, str]:
    """Return (freq_file, cache_file) paths for GEV parameterisation."""
    freq_file  = os.path.join(data_folder, f"{TC_CUTOFF}_orig_freq.tsv")
    cache_file = os.path.join(data_folder, f"gev_params_tc{TC_CUTOFF}_bw{GEV_BIN_WIDTH}.tsv")
    return freq_file, cache_file


def get_target_files(data_folder: str) -> list[str]:
    """Cache and return list of target .tsv files from data_folder."""
    if data_folder not in _TARGET_FILES_CACHE:
        files = []
        for folder in os.listdir(data_folder):
            if not os.path.isdir(os.path.join(data_folder, folder)):
                continue
            for f in os.listdir(os.path.join(data_folder, folder)):
                full_path = os.path.join(data_folder, folder, f)
                if os.path.isfile(full_path) and full_path.endswith(".tsv"):
                    files.append(full_path)
        _TARGET_FILES_CACHE[data_folder] = files
    return _TARGET_FILES_CACHE[data_folder]


def preload_all_datasets(datasets: dict[str, str]) -> None:
    """Warm the target-file cache for every configured ChEMBL version at startup."""
    for version, data_folder in datasets.items():
        if not os.path.isdir(data_folder):
            print(f"Warning: ChEMBL {version} dataset folder not found: {data_folder}")
            continue
        files = get_target_files(data_folder)
        print(f"Preloaded ChEMBL {version}: {len(files)} target files from {data_folder}")
