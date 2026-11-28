"""
Style 2 Reference — Cloud Icon Clusters ("Diagram as Code" / mingrammer Style)

Pure-Python vector cloud icon tiles inside pale-blue cluster containers with
crisp orthogonal Manhattan connectors—requires zero external Graphviz binary.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from diagram_kit import draw_cloud_cluster, draw_cloud_tile, draw_ortho_connector, new_canvas, save_canvas  # noqa: E402

OUT_DIR = os.path.join(os.path.dirname(__file__), "previews")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_PATH = os.path.join(OUT_DIR, "02_cloud_icons.png")


def build():
    fig, ax = new_canvas(11.5, 6.8, bg="#FFFFFF")

    # Clusters
    draw_cloud_cluster(ax, 4.95, 0.82, 1.85, 5.28, "Services")
    draw_cloud_cluster(ax, 7.65, 3.45, 3.25, 2.05, "DB Cluster")

    # Network Entry Tiles (Purple)
    draw_cloud_tile(ax, 1.45, 3.40, "dns", kind="network", glyph="dns")
    draw_cloud_tile(ax, 3.35, 3.40, "lb", kind="network", glyph="lb")

    # Compute Service Replicas (Orange)
    draw_cloud_tile(ax, 5.88, 5.05, "web3", kind="compute", glyph="cube")
    draw_cloud_tile(ax, 5.88, 3.40, "web1", kind="compute", glyph="cube")
    draw_cloud_tile(ax, 5.88, 1.75, "web2", kind="compute", glyph="cube")

    # Database & Cache Tiles (Royal Blue)
    draw_cloud_tile(ax, 8.48, 4.40, "userdb", kind="database", glyph="db")
    draw_cloud_tile(ax, 10.08, 4.40, "userdb ro", kind="database", glyph="db")
    draw_cloud_tile(ax, 8.48, 2.25, "memcached", kind="database", glyph="cache")

    # Orthogonal Connectors: dns -> lb -> [web3, web1, web2]
    draw_ortho_connector(ax, [(1.95, 3.40), (2.83, 3.40)])
    draw_ortho_connector(ax, [(3.85, 3.40), (4.42, 3.40), (4.42, 5.05), (5.36, 5.05)])
    draw_ortho_connector(ax, [(3.85, 3.40), (5.36, 3.40)])
    draw_ortho_connector(ax, [(3.85, 3.40), (4.42, 3.40), (4.42, 1.75), (5.36, 1.75)])

    # Orthogonal Connectors: [web3, web1, web2] -> userdb & memcached
    # Clean separate vertical channels (x=7.10 for DB, x=7.38 for cache) so buses stay clear
    draw_ortho_connector(ax, [(6.38, 5.15), (7.10, 5.15), (7.10, 4.52), (7.96, 4.52)])
    draw_ortho_connector(ax, [(6.38, 3.52), (7.10, 3.52), (7.10, 4.40), (7.96, 4.40)])
    draw_ortho_connector(ax, [(6.38, 1.87), (7.10, 1.87), (7.10, 4.28), (7.96, 4.28)])

    draw_ortho_connector(ax, [(6.38, 4.92), (7.38, 4.92), (7.38, 2.38), (7.96, 2.38)])
    draw_ortho_connector(ax, [(6.38, 3.28), (7.38, 3.28), (7.38, 2.25), (7.96, 2.25)])
    draw_ortho_connector(ax, [(6.38, 1.63), (7.38, 1.63), (7.38, 2.12), (7.96, 2.12)])

    # Primary-Replica link inside DB Cluster
    draw_ortho_connector(ax, [(8.98, 4.40), (9.58, 4.40)], arrow=False)

    # Bottom caption (matches mingrammer/diagrams Diagram("Clustered Web Services"))
    ax.text(5.88, 0.35, "Clustered Web Services", ha="center", va="center", fontsize=10.5, color="#1E293B")

    save_canvas(fig, OUT_PATH, bg="#FFFFFF")
    print(f"[Style 2] Saved -> {OUT_PATH}")


if __name__ == "__main__":
    build()
