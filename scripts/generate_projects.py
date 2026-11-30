#!/usr/bin/env python3
"""Build assets/projects/<repo>.svg — one animated card per featured project.

Each card pairs a looping line-art scene (project_scenes.py) with the project's
type, name, summary and stack. The cards are separate images so the README can
link every one of them to its repository.

Run: python3 scripts/generate_projects.py [--user Adyansh04] [--out-dir assets/projects]
     python3 scripts/generate_projects.py --readme      # print the README markup
Star counts are read from the GitHub API when it is reachable (GITHUB_TOKEN is
optional); otherwise the counts stored below are used.
"""
import argparse
import html
import os
import textwrap
import xml.dom.minidom

import project_scenes as S
from generate_stats import api

BG, PANEL, EDGE, TEXT, SOFT, AMBER = "#0d1117", "#161B22", "#30363D", "#E6EDF3", "#A3ADB8", "#D29922"
SANS = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
W, H = 420, 156
WRAP, LINES = 41, 4                      # summary: characters per line, lines available

KIND = {                                 # accent colour, scene backdrop
    "stack": ("#3FB950", "#0b1c13"),
    "perception": ("#58A6FF", "#0a1727"),
    "ai": ("#A371F7", "#140e25"),
    "mobile": ("#F0883E", "#201407"),
    "tooling": ("#39C5CF", "#07191c"),
}

GROUPS = [
    ("ROBOT AUTONOMY STACKS", ["grove-g1", "SightHound", "go2-ros2-inspection", "piper-stack"]),
    ("PERCEPTION, WORLD MODELS & AI AGENTS", ["canopy", "nervros", "whycode", "olive", "whycode-sim", "sepsis-atlas"]),
    ("MOBILE ROBOTS & DRONES", ["AgroBot", "R2-Robocon", "omnibot", "eyrc23_gg_1306", "SkyNet-ROS2", "TelloEDU-ROS2"]),
    ("GAME AI & DEVELOPER TOOLING", ["hex-game-hackathon", "itestra-hackathon", "ros-docker-dev", "ros2-project-template"]),
]

PROJECTS = {p["repo"]: p for p in [
    dict(repo="grove-g1", name="grove-g1", scene="grove", kind="stack", stars=99, tag="HUMANOID · AUTONOMY STACK",
         brief="Autonomy stack for the Unitree G1 humanoid: a learned walking policy, Nav2, MoveIt 2 and "
               "behaviour-tree missions, built sim-first on MuJoCo.",
         tech=["ROS 2 Jazzy", "MuJoCo", "Nav2", "MoveIt 2", "BT.CPP"]),
    dict(repo="SightHound", name="SightHound", scene="sighthound", kind="stack", stars=1, tag="QUADRUPED · SITE SAFETY PATROL",
         award="WINNER · CTRL HACKATHON 2026",
         brief="Turns a Unitree B2 into a site safety inspector: maps a construction site, inspects every ladder "
               "and writes the protocol with photo evidence.",
         tech=["Unitree B2", "SAM 3.1", "canopy", "NervROS"]),
    dict(repo="go2-ros2-inspection", name="go2-ros2-inspection", scene="go2", kind="stack", stars=4,
         tag="QUADRUPED · FACILITY INSPECTION",
         brief="A Unitree Go2 maps an unknown facility, splits it into zones and inspects each with an "
               "open-vocabulary detector, driven by plain language over MCP.",
         tech=["RTAB-Map", "Nav2", "YOLOE", "MCP"]),
    dict(repo="piper-stack", name="piper-stack", scene="piper", kind="stack", stars=1, tag="MANIPULATION · SIM-TO-REAL",
         brief="ROS 2 stack for the AgileX Piper arm: C++ ros2_control over CAN, Isaac Sim and Isaac Lab for "
               "training, and pick-and-place skills on a behaviour tree.",
         tech=["ros2_control", "Isaac Sim", "Isaac Lab", "LeRobot"]),

    dict(repo="canopy", name="canopy", scene="canopy", kind="perception", stars=4, tag="WORLD MODEL · SEMANTIC MAPPING",
         brief="A semantic world model on the SLAM map: rooms, doorways, objects and camera coverage, "
               "filled in by exploration and open-vocabulary detection.",
         tech=["C++20", "SAM 3.1", "YOLOE", "SigLIP 2"]),
    dict(repo="nervros", name="NervROS", scene="nervros", kind="ai", stars=3, tag="AI AGENT · LANGUAGE → MISSIONS",
         brief="Talk to your ROS 2 robot. A Rust agent that sees through its cameras and turns requests into "
               "behaviour-tree missions you approve before anything moves.",
         tech=["Rust", "VLM", "Nav2", "MoveIt", "local model"]),
    dict(repo="whycode", name="whycode", scene="whycode", kind="perception", stars=5, tag="PERCEPTION · FIDUCIAL MARKERS",
         brief="C++20 detector for WhyCon / WhyCode markers: ID, 6-DoF pose and tracking in about 1.3 ms per 720p "
               "frame on one core, benchmarked against AprilTag.",
         tech=["C++20", "ROS 2", "Isaac Sim"]),
    dict(repo="olive", name="OLIVE", scene="olive", kind="perception", stars=2, tag="SLAM · MULTI-SENSOR FUSION",
         brief="Factor-graph fusion of LiDAR, IMU, wheel encoders, fiducials and vision on GTSAM iSAM2: about "
               "2 cm over 56 m loops, a drop-in backend for Nav2.",
         tech=["C++20", "GTSAM", "iSAM2", "LIO"]),
    dict(repo="whycode-sim", name="whycode-sim", scene="wsim", kind="perception", stars=1, tag="SIMULATION · DETECTOR BENCHMARK",
         brief="Isaac Sim warehouse for benchmarking marker detectors: a Nova Carter loops past the markers and "
               "records camera, odometry and exact ground-truth poses.",
         tech=["Isaac Sim", "ROS 2 Jazzy", "Nova Carter", "rosbag"]),
    dict(repo="sepsis-atlas", name="Sepsis Atlas", scene="sepsis", kind="ai", stars=1, tag="LLM · EVIDENCE EXTRACTION",
         brief="Turns sepsis research PDFs into source-grounded evidence tables: local indexing, "
               "schema-validated rows, verified quotes and confidence scores.",
         tech=["Streamlit", "ChromaDB", "RAG", "Python"]),

    dict(repo="AgroBot", name="AgroBot", scene="agro", kind="mobile", stars=3, tag="FIELD ROBOT · COTTON HARVESTING",
         brief="Cotton-plucking robot on an omni X-drive base: YOLO finds the bolls, the robot aligns, and "
               "a lift and claw pluck them. Dual ESP32 micro-ROS firmware.",
         tech=["ROS 2", "YOLO", "micro-ROS", "ESP32", "depth camera"]),
    dict(repo="R2-Robocon", name="R2-Robocon", scene="r2", kind="mobile", stars=3, tag="COMPETITION ROBOT · ROBOCON 2024",
         brief="Autonomous robot for ABU Robocon 2024: camera-based ball and silo tracking, line following, and "
               "micro-ROS linking ROS 2 to the microcontrollers.",
         tech=["ROS 2", "micro-ROS", "Python", "URDF"]),
    dict(repo="omnibot", name="omnibot", scene="omni", kind="mobile", stars=4, tag="OMNIDIRECTIONAL AMR · KIWI DRIVE",
         brief="Three-wheel kiwi-drive robot in ROS 2: ros2_control omnidirectional controller, EKF localization, "
               "RPLidar SLAM mapping and a Gazebo simulation.",
         tech=["ROS 2", "ros2_control", "EKF", "SLAM Toolbox", "Gazebo"]),
    dict(repo="eyrc23_gg_1306", name="GeoGuide", scene="eyrc", kind="mobile", stars=2, tag="COMPETITION · E-YANTRA 2023",
         brief="e-Yantra Robotics Competition 2023, GeoGuide theme: CNN event classification, QGIS "
               "georeferencing and ArUco tracking from an overhead camera.",
         tech=["PyTorch", "OpenCV", "ArUco", "QGIS"]),
    dict(repo="SkyNet-ROS2", name="SkyNet-ROS2", scene="skynet", kind="mobile", stars=2, tag="DRONE · MAPPING & NAVIGATION",
         brief="ROS 2 package for Crazyflie 2.1 drones: video streaming, mapping and navigation on ROS 2 Humble, "
               "with keyboard teleoperation.",
         tech=["ROS 2 Humble", "Crazyflie 2.1", "C++"]),
    dict(repo="TelloEDU-ROS2", name="TelloEDU-ROS2", scene="tello", kind="mobile", stars=2, tag="DRONE · VISUAL TRACKING",
         brief="ROS 2 control for Tello EDU drones: ArUco marker tracking, YOLO object detection and tracking, a "
               "custom keyboard controller and swarm scripts.",
         tech=["ROS 2 Humble", "ArUco", "YOLO", "swarm"]),

    dict(repo="hex-game-hackathon", name="Hex Game AI", scene="hex", kind="ai", stars=1, tag="GAME AI · ALPHA-BETA SEARCH",
         award="WON THE FINAL",
         brief="Agents for 11×11 Hex, from a naive heuristic to the alpha-beta searcher that won the hackathon "
               "final, plus a stronger resistance-based rewrite.",
         tech=["Python", "alpha-beta", "numpy"]),
    dict(repo="itestra-hackathon", name="itestra Snake bot", scene="snake", kind="ai", stars=0, tag="GAME AI · REAL-TIME BOT",
         award="2ND PLACE",
         brief="Real-time bot for a multiplayer Snake arena, built at the itestra hackathon: a Python client with "
               "an arena runner, replay parser and decision log.",
         tech=["Python", "real-time"]),
    dict(repo="ros-docker-dev", name="ros-docker-dev", scene="docker", kind="tooling", stars=2, tag="TOOLING · GPU DEV CONTAINERS",
         brief="Docker dev environments for ROS 1 Noetic and ROS 2 Humble to Rolling with CUDA and cuDNN, GPU "
               "vision libraries, CI publishing and per-distro tests.",
         tech=["Docker", "CUDA", "ROS 1 + 2", "GitHub Actions"]),
    dict(repo="ros2-project-template", name="ros2-project-template", scene="template", kind="tooling", stars=1,
         tag="TOOLING · PROJECT TEMPLATE",
         brief="Compose-first ROS 2 template: Docker Compose runtime, VS Code Dev Containers, GPU and GUI support, "
               "and one config for clangd, clang-format and Ruff.",
         tech=["Docker Compose", "Dev Containers", "clangd", "Ruff"]),
]}

esc = html.escape


def text(x, y, s, size, fill=TEXT, anchor="start", weight="normal", spacing=0):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x:.5g}" y="{y:.5g}" font-size="{size:.4g}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}"{ls}>{esc(str(s))}</text>')


def pill(x, y, label, size, fg, bg=PANEL, edge=EDGE, weight="normal", spacing=0):
    w = len(label) * (size * 0.58 + spacing) + 14
    return (f'<rect x="{x:.5g}" y="{y}" width="{w:.5g}" height="{size + 8:.4g}" rx="{(size + 8) / 2:.4g}" fill="{bg}" stroke="{edge}"/>'
            + text(x + w / 2, y + size + 2.4, label, size, fg, "middle", weight, spacing)), w


def card(p, stars):
    accent, tint = KIND[p["kind"]]
    rows = textwrap.wrap(p["brief"], WRAP)
    assert len(rows) <= LINES, f'{p["repo"]}: summary needs {len(rows)} lines, the card has {LINES}'
    box = 'x="10" y="10" width="182" height="110" rx="8"'
    b = (f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="{BG}" stroke="{EDGE}"/>'
         f'<rect {box} fill="{tint}"/><rect {box} fill="url(#dots)"/><rect {box} fill="none" stroke="{accent}" stroke-opacity=".28"/>'
         f'<g transform="translate(13,12.2) scale(.88)">{S.SCENES[p["scene"]](accent)}</g>'
         + text(204, 25, p["tag"], 8.4, accent, weight="bold", spacing=.6)
         + text(204, 47, p["name"], min(17.5, 307 / len(p["name"])), weight="bold")
         + (text(408, 47, f"★ {stars}", 11, AMBER, "end", "bold") if stars else "")
         + "".join(text(204, 64 + i * 13.4, r, 10.2, SOFT) for i, r in enumerate(rows)))
    x = 10
    labels = ([(p["award"], 8, AMBER, "#211a08", "#6b5512", "bold", .4)] if p.get("award") else []) \
        + [(t, 8.6, SOFT, PANEL, EDGE, "normal", 0) for t in p["tech"]]
    for label in labels:
        markup, w = pill(x, 129, *label)
        assert x + w <= W - 10, f'{p["repo"]}: "{label[0]}" does not fit on the chip row'
        b, x = b + markup, x + w + 5
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="{esc(p["name"])}"><title>{esc(p["name"])}</title>'
            f'<style>text{{font-family:{SANS}}}.m{{font-family:{MONO}}}</style>'
            f'<defs><pattern id="dots" width="12" height="12" patternUnits="userSpaceOnUse">'
            f'<circle cx="1.5" cy="1.5" r=".8" fill="#fff" fill-opacity=".06"/></pattern></defs>{b}</svg>')


def live_stars(user):
    """Current star count per repository; empty when the API cannot be reached."""
    token, out, page = os.environ.get("GITHUB_TOKEN"), {}, 1
    try:
        while True:
            batch = api(f"https://api.github.com/users/{user}/repos?per_page=100&page={page}", token)
            out.update((r["name"], r["stargazers_count"]) for r in batch)
            if len(batch) < 100:
                return out
            page += 1
    except OSError as e:
        print(f"star counts: API unavailable ({e}); using the stored values")
        return {}


def readme(user):
    """The README markup: one centred label per group, cards two to a row."""
    out = []
    for title, repos in GROUPS:
        out.append(f'<p align="center"><sub><b>{esc(title)}</b></sub></p>\n<p align="center">')
        for repo in repos:
            p = PROJECTS[repo]
            out.append(f'  <a href="https://github.com/{user}/{repo}" title="{esc(p["name"])} — {esc(p["brief"])}">'
                       f'<img src="./assets/projects/{repo.lower()}.svg" width="49.4%" alt="{esc(p["name"])}"/></a>')
        out.append("</p>\n")
    return "\n".join(out).rstrip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="Adyansh04")
    ap.add_argument("--out-dir", default="assets/projects")
    ap.add_argument("--readme", action="store_true", help="print the README markup instead of writing cards")
    args = ap.parse_args()
    assert sorted(r for _, repos in GROUPS for r in repos) == sorted(PROJECTS), "GROUPS and PROJECTS list different repositories"
    if args.readme:
        print(readme(args.user))
        return
    stars = live_stars(args.user)
    os.makedirs(args.out_dir, exist_ok=True)
    for repo, p in PROJECTS.items():
        svg = card(p, stars.get(repo, p["stars"]))
        xml.dom.minidom.parseString(svg)
        with open(f"{args.out_dir}/{repo.lower()}.svg", "w") as f:
            f.write(svg)
    print(f"wrote {len(PROJECTS)} cards to {args.out_dir}")


if __name__ == "__main__":
    main()
