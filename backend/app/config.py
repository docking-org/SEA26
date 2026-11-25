import os
from dotenv import load_dotenv

dotenv_path = os.path.join(os.path.dirname(__file__), "../.env")
load_dotenv()

class Config(object):
    SEA_DATA_FOLDER = os.getenv("SEA_DATA_FOLDER")
    SEA_SCRIPT = os.getenv("SEA_SCRIPT")
    SEA_JOB_DIR = os.getenv("SEA_JOB_DIR")


def get_chembl_datasets() -> dict[str, str]:
    """Discover ChEMBL datasets.

    Priority:
    1. CHEMBL_DATASETS env var ("ver:path,ver:path,...") — explicit override.
    2. Auto-scan subdirectories of SEA_DATA_FOLDER: any subdir containing a
       gev_params_tc*.tsv file is treated as a dataset, keyed by dir name.
    3. Fall back to treating SEA_DATA_FOLDER itself as a single dataset.
    """
    raw = os.getenv("CHEMBL_DATASETS", "").strip()
    if raw:
        result = {}
        for pair in raw.split(","):
            pair = pair.strip()
            if ":" in pair:
                ver, path = pair.split(":", 1)
                result[ver.strip()] = path.strip()
        if result:
            return result

    base_dir = (os.getenv("SEA_DATASETS_BASE") or os.getenv("SEA_DATA_FOLDER", "")).strip()
    if not base_dir or not os.path.isdir(base_dir):
        return {}

    result = {}
    try:
        for entry in sorted(os.scandir(base_dir), key=lambda e: e.name):
            if not os.path.isdir(entry.path):
                continue
            try:
                has_gev = any(
                    f.name.startswith("gev_params_tc") and f.name.endswith(".tsv")
                    for f in os.scandir(entry.path)
                    if os.path.isfile(f.path)
                )
            except OSError:
                continue
            if has_gev:
                result[entry.name] = entry.path
    except OSError:
        pass

    if not result:
        # base_dir is itself a single dataset (no version subdirs)
        default_ver = os.getenv("CHEMBL_DEFAULT_VERSION", "default")
        result[default_ver] = base_dir

    return result


def get_default_chembl_version() -> str:
    default = os.getenv("CHEMBL_DEFAULT_VERSION", "").strip()
    if default:
        return default
    datasets = get_chembl_datasets()
    if not datasets:
        return ""
    def _sort_key(v):
        try:
            return (0, int(v))
        except ValueError:
            return (1, v)
    return max(datasets, key=_sort_key)