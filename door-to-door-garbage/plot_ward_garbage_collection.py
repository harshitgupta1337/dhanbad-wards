"""Plot ward-wise door-to-door garbage collection status in Dhanbad."""

from pathlib import Path

import contextily as cx
import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch


HERE = Path(__file__).parent
WARD_FILE = HERE.parent / "wards.geojson"
SURVEY_FILE = HERE / "google-form-responses-06Sep2026.csv"
OUTPUT_FILE = HERE / "ward-garbage-collection.png"

STATUS_COLORS = {
    0: "#D73027",
    1: "#F9D423",
    2: "#2878B5",
}
NO_DATA_COLOR = "#C8C8C8"


def calculate_final_statuses(responses):
    """Return each ward's most reported status, preferring higher ties."""
    counts = (
        responses.groupby(["Ward Number", "Collection Status"])
        .size()
        .rename("response_count")
        .reset_index()
    )
    return (
        counts.sort_values(
            ["Ward Number", "response_count", "Collection Status"],
            ascending=[True, False, False],
        )
        .drop_duplicates("Ward Number")
        .set_index("Ward Number")["Collection Status"]
    )


def main():
    wards = gpd.read_file(WARD_FILE)
    responses = pd.read_csv(SURVEY_FILE)
    responses["Ward Number"] = pd.to_numeric(
        responses["Ward Number"], errors="raise"
    ).astype(int)
    responses["Collection Status"] = pd.to_numeric(
        responses["Collection Status"], errors="raise"
    ).astype(int)

    invalid_statuses = sorted(set(responses["Collection Status"]) - set(STATUS_COLORS))
    if invalid_statuses:
        raise ValueError(f"Unexpected collection statuses: {invalid_statuses}")

    unknown_wards = sorted(set(responses["Ward Number"]) - set(wards["ward_no"]))
    if unknown_wards:
        raise ValueError(
            f"Survey contains ward numbers missing from GeoJSON: {unknown_wards}"
        )

    final_statuses = calculate_final_statuses(responses)
    wards["final_status"] = wards["ward_no"].map(final_statuses)
    wards["fill_color"] = (
        wards["final_status"].map(STATUS_COLORS).fillna(NO_DATA_COLOR)
    )

    print(
        f"{len(wards)} wards found; "
        f"{wards['final_status'].notna().sum()} have survey data"
    )
    print(final_statuses.sort_index().to_string())

    wards = wards.to_crs(epsg=3857)
    figure, ax = plt.subplots(figsize=(11, 11))
    wards.plot(
        ax=ax,
        color=wards["fill_color"],
        edgecolor="#242424",
        linewidth=0.8,
        alpha=0.72,
        zorder=1,
    )
    cx.add_basemap(ax, source=cx.providers.Esri.WorldStreetMap)

    for _, ward in wards.iterrows():
        label_point = ward.geometry.representative_point()
        ax.text(
            label_point.x,
            label_point.y,
            str(ward["ward_no"]),
            ha="center",
            va="center",
            fontsize=8,
            fontweight="bold",
            color="#111111",
            zorder=2,
        )

    legend_items = [
        Patch(facecolor=STATUS_COLORS[0], edgecolor="#242424", label="No collection"),
        Patch(
            facecolor=STATUS_COLORS[1],
            edgecolor="#242424",
            label="Irregular collection",
        ),
        Patch(
            facecolor=STATUS_COLORS[2],
            edgecolor="#242424",
            label="Regular collection",
        ),
        Patch(facecolor=NO_DATA_COLOR, edgecolor="#242424", label="No survey data"),
    ]
    ax.legend(
        handles=legend_items,
        title="Collection status",
        loc="lower left",
        framealpha=0.95,
    )
    ax.set_title(
        "Door-to-Door Garbage Collection by Ward\n"
        "Dhanbad Municipal Corporation",
        fontsize=16,
        fontweight="bold",
        pad=14,
    )
    ax.set_axis_off()
    figure.tight_layout()
    figure.savefig(OUTPUT_FILE, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(figure)
    print(f"Saved map to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()