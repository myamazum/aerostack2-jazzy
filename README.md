**English** | [日本語](README.ja.md)

<p align="center">
  <a href="https://aerostack2.org">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.png">
      <img src=".github/assets/banner.png" alt="Aerostack2: build and fly aerial robots on ROS 2" width="100%">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://github.com/aerostack2/aerostack2/actions/workflows/ci.yaml"><img src="https://github.com/aerostack2/aerostack2/actions/workflows/ci.yaml/badge.svg?branch=main" alt="CI"></a>
  <a href="https://app.codecov.io/gh/aerostack2/aerostack2"><img src="https://codecov.io/gh/aerostack2/aerostack2/graph/badge.svg" alt="Coverage"></a>
  <a href="https://docs.ros.org/en/humble/"><img src="https://img.shields.io/badge/ROS_2-Humble-22314E?logo=ros&logoColor=white" alt="ROS 2 Humble"></a>
  <a href="https://docs.ros.org/en/jazzy/"><img src="https://img.shields.io/badge/ROS_2-Jazzy-22314E?logo=ros&logoColor=white" alt="ROS 2 Jazzy"></a>
  <a href="https://pixi.sh"><img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/prefix-dev/pixi/main/assets/badge/v0.json" alt="Pixi"></a>
  <a href="https://arxiv.org/abs/2303.18237"><img src="https://img.shields.io/badge/arXiv-2303.18237-b31b1b.svg" alt="arXiv"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-BSD_3--Clause-blue.svg" alt="License"></a>
</p>

<p align="center">
  <a href="https://aerostack2.org">Website</a> ·
  <a href="https://github.com/aerostack2/aerostack2/discussions">Discussions</a> ·
  <a href="https://github.com/aerostack2/aerostack2/issues">Issues</a>
</p>

Aerostack2 is an open source framework for developing multi-robot aerial systems, built on ROS 2.

- **ROS 2 native.** Every component is a ROS 2 node with standard topics, services and actions.
- **Modular.** Controllers, state estimators, behaviors and planners are plugins you can swap without touching the rest of the stack.
- **Platform independent.** The same mission runs in simulation and on real aircraft, so moving from sim to real is a configuration change.
- **Behavior based.** Missions are built from reusable behaviors, driven from Python or behavior trees.
- **Swarm ready.** Multi-drone namespacing and coordination are part of the design, not an add-on.

https://github.com/user-attachments/assets/f0dcbd75-bcbb-4bd8-a168-14ee1f9b1481

# Aerostack2 — aerostack2-jazzy fork

## About this fork (added by myamazum)

[myamazum/aerostack2-jazzy](https://github.com/myamazum/aerostack2-jazzy) is maintained
by [myamazum](https://github.com/myamazum) to run ROS 2 Jazzy through Pixi / RoboStack
on Ubuntu 22.04 and 24.04. It adds Jazzy defaults, dependency fixes, bounded
communication waits and regression tests. Earlier local build verification used
Ubuntu 22.04.5; see [verification notes](docs/jazzy/VERIFICATION.md) for the revision
and scope of each validation run. Ubuntu 24.04 remains an intended host target.

Upstream `main` is merged through
[`20009f4b80c5485f669f4d49121973b07a67daca`](https://github.com/aerostack2/aerostack2/commit/20009f4b80c5485f669f4d49121973b07a67daca).
The [consolidated patch](patch/aerostack2-jazzy-r3.patch) reproduces this fork's
changes on a clean checkout of that exact commit. Build outputs and local logs
are excluded. The older r2 patch targeted `19c39730` and is superseded.

```bash
git apply --check /absolute/path/to/aerostack2-jazzy-r3.patch
git apply /absolute/path/to/aerostack2-jazzy-r3.patch
```

This checkout already includes the changes. The fork is maintained independently
of upstream; attribution does not imply upstream endorsement. Upstream badges
above describe upstream. Fork CI (`main`):
[![ROS CI](https://github.com/myamazum/aerostack2-jazzy/actions/workflows/ci.yaml/badge.svg?branch=main)](https://github.com/myamazum/aerostack2-jazzy/actions/workflows/ci.yaml)
[![Pixi workspace](https://github.com/myamazum/aerostack2-jazzy/actions/workflows/pixi-build-workspace.yaml/badge.svg?branch=main)](https://github.com/myamazum/aerostack2-jazzy/actions/workflows/pixi-build-workspace.yaml)
[![Jazzy regression](https://github.com/myamazum/aerostack2-jazzy/actions/workflows/jazzy-regression.yaml/badge.svg?branch=main)](https://github.com/myamazum/aerostack2-jazzy/actions/workflows/jazzy-regression.yaml)

Docker and Pixi release publishing is restricted to the upstream repository.
Build and regression checks do not require publishing credentials.

## Pixi / ROS 2 Jazzy (fork setup)

Use Pixi 0.83.0 or newer in a shell without an apt ROS setup sourced:

```bash
pixi install --locked
pixi run --as-is jazzy-check
pixi run --as-is ros2 pkg prefix as2_core
pixi shell
```

Jazzy is the default environment; explicit `jazzy` and `humble` environments are
available. `ros2 run` and `ros2 launch` are included. For additional protocol tests,
choose an unused ROS domain:

```bash
pixi install --locked -e jazzy-tests
AS2_TEST_DOMAIN_ID=71 pixi run --as-is -e jazzy-tests jazzy-test
```

Build a local Jazzy Docker image with
`docker compose -f docker/compose.yaml build jazzy`. See the
[Jazzy setup and regression notes](docs/jazzy/README.md) for details.

## Getting started

Follow the [installation guide](https://aerostack2.org/docs/getting-started/installation), then the [quickstart](https://aerostack2.org/docs/getting-started/quickstart) for a first flight.

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md), then open an [issue](https://github.com/aerostack2/aerostack2/issues) or a pull request. New features start with an issue, not a pull request. AI-assisted contributions are welcome and must follow the [AI Usage Policy](AI_POLICY.md).

## Credits

Aerostack2 was created by its upstream authors and contributors. Their copyright
notices and [BSD-3-Clause license](LICENSE) are retained.

**Fork author and maintainer: [myamazum](https://github.com/myamazum).** Fork additions
cover Pixi/Jazzy adaptation, dependency and communication-timeout fixes, fleet UI,
tests, documentation and the consolidated patch. Original additions in this fork
also use BSD-3-Clause. Dependencies retain their own licenses. See
[CONTRIBUTING.md](CONTRIBUTING.md) for attribution and redistribution requirements.

## Citation

If you use Aerostack2 in academic work, please cite:

```bibtex
@article{fernandez2023aerostack2,
  title   = {Aerostack2: A Software Framework for Developing Multi-robot Aerial Systems},
  author  = {Fernandez-Cortizas, Miguel and Molina, Martin and Arias-Perez, Pedro and Perez-Segui, Rafael and Perez-Saura, David and Campoy, Pascual},
  journal = {arXiv preprint arXiv:2303.18237},
  year    = {2023}
}
```

## License

Aerostack2 is released under the [BSD 3-Clause License](LICENSE).
