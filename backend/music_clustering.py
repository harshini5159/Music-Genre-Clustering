
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Save plots without opening a window.

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

BASE_DIR = Path(__file__).resolve().parent
INPUT_CSV = BASE_DIR / "audio_features.csv"
OUTPUT_CSV = BASE_DIR / "clustered_songs.csv"
OUTPUT_PLOT = BASE_DIR / "music_clusters.png"

# These fields identify songs; they are not audio features.
METADATA_COLUMNS = {
    "filename", "title", "artist", "language", "genre"
}


def main():
    if not INPUT_CSV.exists():
        print(f"ERROR: Feature file not found: {INPUT_CSV}")
        print("Run audio_analysis.py first.")
        return

    df = pd.read_csv(INPUT_CSV)

    if len(df) < 2:
        print("At least two analyzed songs are needed.")
        return

    # Select only numeric audio-feature columns.
    feature_columns = [
        column for column in df.select_dtypes(include=[np.number]).columns
        if column not in METADATA_COLUMNS
    ]

    if not feature_columns:
        print("ERROR: No numeric audio features were found.")
        return

    # Replace invalid values and remove features with no usable variation.
    features = df[feature_columns].replace([np.inf, -np.inf], np.nan)
    features = features.fillna(features.median())
    features = features.loc[:, features.nunique(dropna=True) > 1]

    if features.shape[1] == 0:
        print("ERROR: Audio features have no variation.")
        return

    # Standardize features so large-scale values do not dominate.
    scaler = StandardScaler()
    X = scaler.fit_transform(features)

    # With very few songs, clusters are only a technical demonstration.
    n_clusters = min(3, len(df) - 1)

    model = KMeans(
        n_clusters=n_clusters,
        random_state=42,
        n_init=10
    )
    labels = model.fit_predict(X)

    df["cluster"] = labels

    # PCA visualization. Use one component if only one usable feature remains.
    n_components = min(2, X.shape[0], X.shape[1])
    pca = PCA(n_components=n_components)
    reduced = pca.fit_transform(X)

    df["pca_1"] = reduced[:, 0]
    df["pca_2"] = reduced[:, 1] if n_components > 1 else 0.0

    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")

    # Save a plot of songs in the reduced feature space.
    plt.figure(figsize=(9, 6))

    for cluster_id in sorted(set(labels)):
        mask = labels == cluster_id
        plt.scatter(
            reduced[mask, 0],
            reduced[mask, 1] if n_components > 1 else np.zeros(mask.sum()),
            label=f"Cluster {cluster_id}",
            s=100
        )

        for index in np.where(mask)[0]:
            filename = str(df.iloc[index].get("filename", f"Song {index + 1}"))
            label_text = filename if len(filename) <= 28 else filename[:25] + "..."
            plt.annotate(
                label_text,
                (reduced[index, 0],
                 reduced[index, 1] if n_components > 1 else 0),
                xytext=(5, 5),
                textcoords="offset points",
                fontsize=8
            )

    plt.title("Music Clusters (PCA Projection)")
    plt.xlabel("PCA component 1")
    plt.ylabel("PCA component 2" if n_components > 1 else "No second component")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_PLOT, dpi=150)
    plt.close()

    print(f"Songs processed: {len(df)}")
    print(f"Audio features used: {features.shape[1]}")
    print(f"Clusters created: {n_clusters}")

    if len(set(labels)) > 1 and len(set(labels)) < len(df):
        score = silhouette_score(X, labels)
        print(f"Silhouette score: {score:.3f}")
    else:
        print("Silhouette score not available for this clustering.")

    print("\nSongs by cluster:")
    for _, row in df.iterrows():
        print(f"  Cluster {row['cluster']}: {row.get('filename', 'Unknown song')}")

    print(f"\nCluster results saved to: {OUTPUT_CSV}")
    print(f"PCA plot saved to: {OUTPUT_PLOT}")
    print("\nNote: With only two songs, clusters are a demonstration,")
    print("not reliable evidence of musical similarity.")


if __name__ == "__main__":
    main()
