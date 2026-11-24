from core.constants import DATASET_DIR_NAME, DATASOURCE_KAGGLEHUB_ID, DATASET_FILE_NAME
from core.util.Conversions import translate_bv_to_rgbhex, estimate_radius, estimate_parallax
import math


def download_dataset(force_download=False):
    import kagglehub
    import os

    if not os.path.exists("./" + DATASET_DIR_NAME):
        os.makedirs("./" + DATASET_DIR_NAME)

    kagglehub.dataset_download(DATASOURCE_KAGGLEHUB_ID, force_download=force_download, output_dir=DATASET_DIR_NAME)


def build_origin_frame():
    import pandas
    from core.util.Enums import BscColumns
    from core.util.Conversions import translate_parallax_to_ly, translate_time_to_deg
    download_dataset()

    ybsc_df = pandas.read_csv(DATASET_DIR_NAME + '/' + DATASET_FILE_NAME)

    ybsc_curated = pandas.DataFrame()
    ybsc_curated[BscColumns.HR] = ybsc_df["HR"]
    ybsc_curated[BscColumns.NAME] = ybsc_df["Name"]

    ybsc_curated[BscColumns.RAH] = ybsc_df["RAh"]
    ybsc_curated[BscColumns.RAM] = ybsc_df["RAm"]
    ybsc_curated[BscColumns.RAS] = ybsc_df["RAs"]
    ybsc_curated[BscColumns.RA] = translate_time_to_deg(ybsc_curated[BscColumns.RAH], ybsc_curated[BscColumns.RAM], ybsc_curated[BscColumns.RAS])

    ybsc_curated[BscColumns.DEC] = [1 if i == '+' else -1 for i in ybsc_df["DE-"]] * ybsc_df["DEd"]
    ybsc_curated[BscColumns.DECM] = ybsc_df["DEm"]
    ybsc_curated[BscColumns.DECS] = ybsc_df["DEs"]

    ybsc_curated[BscColumns.GLON] = ybsc_df["GLON"]
    ybsc_curated[BscColumns.GLAT] = ybsc_df["GLAT"]

    ybsc_curated[BscColumns.VMAG] = ybsc_df["Vmag"]
    ybsc_curated[BscColumns.BV] = ybsc_df["B-V"]
    ybsc_curated[BscColumns.RADIUS] = estimate_radius(ybsc_curated[BscColumns.BV], ybsc_curated[BscColumns.VMAG])
    ybsc_curated[BscColumns.RGBHEX] = translate_bv_to_rgbhex(ybsc_df["B-V"])
    ybsc_curated[BscColumns.UB] = ybsc_df["U-B"]
    ybsc_curated[BscColumns.SPTYPE] = ybsc_df["SpType"]

    ybsc_curated[BscColumns.PARALLAX] = ybsc_df["Parallax"]
    # is_missing_parallax = ybsc_curated[BscColumns.PARALLAX].isnull()
    # for i in range(len(is_missing_parallax)):
    #     if is_missing_parallax[i]:
    #         ybsc_curated[BscColumns.PARALLAX][i] = estimate_parallax(
    #             ybsc_curated[BscColumns.VMAG][i],
    #             ybsc_curated[BscColumns.SPTYPE][i])
    ybsc_curated = ybsc_curated[ybsc_curated[BscColumns.PARALLAX].notna()]
    #TODO still not okay, bands are formed
    ybsc_curated[BscColumns.LYD] = translate_parallax_to_ly(ybsc_curated[BscColumns.PARALLAX])
    ybsc_curated = ybsc_curated[ybsc_curated[BscColumns.LYD] != math.inf]
    return ybsc_curated