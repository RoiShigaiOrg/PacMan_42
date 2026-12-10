# PacMan Project — Development Timeline

**Project period:** 11 August – 9 December 2026  
**Source:** supplied `git log` export  
**Developers represented in the history:** `lebeyssa` and `Roishigai / Melchior`

## Project at a glance

| Indicator | From the supplied Git history |
|---|---:|
| Commits in the export | 335 |
| Pull-request merge commits | 25 |
| First recorded commit | 11 Aug 2026 — `Initial commit` |
| Latest recorded commit | 9 Dec 2026 — `Sync with main` |

**Author attribution note:** Git records the `Roishigai` and `Melchior Schmitt` identities separately, and records `lebeyssa` through the `jojo2956481` identity (including two email forms). For the two-person overview requested, these identities are grouped as `Roishigai / Melchior` and `lebeyssa`. The raw author identities should be retained if exact Git account attribution is required. Commit counts are author-record counts after this normalization, not measures of effort or lines of code.

| Normalized author | Commits |
|---|---:|
| Roishigai / Melchior | 291 |
| lebeyssa | 44 |

## Timeline and major milestones

The milestones below are selected from commit subjects and pull-request merge messages. They summarize visible development steps rather than claiming that every feature was fully complete on its first commit.

| Date | Milestone | What the history shows | Developer / integration evidence |
|---|---|---|---|
| **11 Aug – 5 Oct** | **Project start and graphical foundation** | Initial repository commit, followed by the early graphical-library wrapper and starting architecture. | Initial commit by Roishigai; PR #1 merged on 5 Oct (`mlx_wrap`). |
| **11–14 Oct** | **Map generation and first game scene** | Map generator integrated into the game, GameScene introduced, and maze/map structure refactored. | PR #6 merged on 14 Oct (`lebeyssa-branch`); PR #8 merged the quick maze refactor. |
| **15–22 Oct** | **Engine and scene-management foundations** | SceneManager moved into the Engine, scenes can be changed dynamically, a clock/FPS loop was added, and map/cell display was refactored. | Scene refactor PR #11 and map refactor PR #13. |
| **23–27 Oct** | **Player movement and entity foundations** | Player coordinates, colliders and movement were introduced; entity code was refactored to support future ghosts. | Player movement PR #15; PR #16 contains a `lebeyssa-branch` contribution. |
| **27 Oct – 9 Nov** | **Ghost pathfinding and behaviour** | Graph representation and A* pathfinding appeared, followed by Blinky and the other ghost classes, chase/flee/death behaviours, and ghost-player collision rules. | Enemy behaviour PR #17 merged on 9 Nov. |
| **9–19 Nov** | **Sprites, animation and game feedback** | Sprite/SpriteSheet loading and animation pipeline were added; Pac-Man and ghost animations, pellets, Pac-Gum and power mode followed. Score scene, play time, score and lives UI also appear in this period. | Sprite PR #19; score/live/power-time work continued into PR #20. |
| **18–27 Nov** | **Menus, options and game modes** | OptionScene and reusable UI components were added; debug settings, screen resolution changes, input and pause panels, GameState modes and configuration-file work followed. | Option scene PR #21; GameState refactor PR #27; mode/config PR #28. |
| **27 Nov – 1 Dec** | **Game completion features and polish** | CheatScene, VictoryScene, instruction screen, ghost/Pac-Man state effects, slow motion, timer fixes and debug-mode integration appear in the log. | Victory/timer work PR #29; debug mode PR #30. |
| **3–7 Dec** | **Packaging, documentation and release preparation** | Packaging work, README completion, score validation, configuration cleanup, CI updates and release/package execution rules were committed. | PRs #31–#34, then final PRs #36 and #37; PR #37 is titled `Project finish`. |
| **9 Dec** | **Latest recorded synchronization** | The latest entry in the supplied export is `Sync with main`. | Commit `20444b3`, authored by RoiShigai. |

## Selected integration points

The export contains **25 pull-request merge commits**. A selection that marks substantial steps in the timeline:

- **5 Oct — PR #1:** starting blocks and graphical-library foundation.
- **14 Oct — PR #6:** map generator integration and GameScene.
- **19 Oct — PR #11:** scene refactor.
- **22 Oct — PR #13:** map refactor.
- **25 Oct — PR #15:** player movement.
- **9 Nov — PR #17:** enemy behaviour.
- **16 Nov — PR #18:** score scene / FileManager and play-time work.
- **19 Nov — PR #19:** sprite pipeline.
- **20 Nov — PR #20:** live score and power-time feature.
- **23 Nov — PR #21:** option scene.
- **24–27 Nov — PRs #27–#28:** GameState refactor and mode/config work.
- **1 Dec — PRs #29–#30:** victory/timer and debug mode.
- **3–4 Dec — PRs #31–#34:** configuration cleanup, final touches, packaging and score validation.
- **7 Dec — PRs #36–#37:** final integration; PR #37 is titled `Project finish`.

## Reading this timeline

- Dates and descriptions are derived from the supplied commit log; milestone groupings are an editorial summary of related commit subjects.
- A merge commit is treated as an integration marker. The history does not prove that every PR was merged only after a formal review.
- Commit totals count commits in this exported history and normalize the author aliases described above. They do not measure workload, feature ownership, code quality, or contribution size.
- Some commit subjects explicitly describe work as experimental, unfinished, or requiring fixes. The timeline therefore uses cautious wording such as “introduced”, “appears in the history”, and “followed by”.

