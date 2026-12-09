*This project has been created as part of the 42 curriculum by melschmi, leybessa*
# PacMan_42

PacMan is a project where we explore the fundation of the Game Development by trying to replicate
the famous game **PacMan**. The main constraint of this project was that we couldn't use a proper 
engine to make that game, the shool only provide us the famous 'MLX' graphic library, which is a small
low level graphical wrapper setting up Vulkan and provide us some primitive API to interact with a window.

## Table of content

- [**Description**](#description)
-  [**Instructions**](#instructions)
- [**Configuration**](#configuration)
- [**Software Architecture**](#general-software-architecture)
- [**Implementation**](#implementation)
- [**Highscore**](#highscore)
- [**Resources**](#resources)

# Description

The goal of this project was to recreate a PacMan like game with some constraints (No engine, Mlx graphical library, Small Procedural TileMap Generator).
This project contains some features as:
- Tiny 2D Game Engine API build from scratch
- Animation and Spritesheet Handler
- Tiny Physical Engine
- HighScore storing mechanics
- Configuration handling
- 2 workable GameMode with their own HighScore table
- Original Game AI (without the bugs)

Beside making the game another main goal of this project was to create the barebone of 
a 2D GameEngine, providing a easy to use and resilient API to create any 2D Games.

# Instructions

This section will detail the relevent information to **install, compile and execute** the project.
The project dependencies are done using uv dependency manager and a Makefile has been given to 
symplify the commands.

To compile and exectute the project you just have to run this command:
```bash
uv run pac-man.py config.json
```

## Makefile commands

**Install:**
```bash
make install
```

**Run:**
```bash
make run
```

**Install && Run:**
```bash
make all
```

**Norm:**
```bash
make lint
```

**Norm strict:**
```bash
make lint-strict
```

**Debug:**
```bash
make debug
```

**Launch Tests:**
```bash
make test
```

**Clean:**
```bash
make clean
```
The project must take exactly one argument which is **the configuration file: config.json**.

The configuration file contain every variable and attribute to setup the Engine and the Game, the implementation of this file will be detailed in the **Configuration** Section of this file.

# Configuration

A mandatory configuration file was required to run the project. The implementation of this file and content wasn't specified. We were free to put any key in it, the only constraint about it was that it must be a json file that could **handle comments** in it.
We used this configuration file for setting up the engine and the game.

## Configuration Format

Here we will detail the configuration file format attended by the program to run.

```text
{
	# Engine related keys
	"dimension": [1920, 1080],
	"available_dimension": {
		"720": [1280, 720],
		"1080": [1920, 1080],
		"1440": [2560, 1440],
		"2160": [3840, 2160]
	},
	#Game related keys
	"UP": 122,
    "DOWN": 115,
    "LEFT": 113,
    "RIGHT": 100,  
	"debug": false,
	"pacgum_points": 10,
	"super_points": 50,
	"ghost_points": 200,
	"lives": 3,
	"level_time": 120,
	"extra_life": 10000,
	"step_level": 3,
	"speed_increase": 0.1,
	"max_speed": 3.0,
    "power_pellet_points": 50,
    "power_duration": 10.0,
    "extra_life_score": 120.0,
    "death_recovery_duration": 3.0,
    "speed_step_levels": 3,
    "max_ghost_combo": 3,
    "max_level": 10
}
```

The configuration file contain 2 distinct parts in it:

- **Engine related keys:** The keys needed by the engine to settup the right environment for the actual game project.
- **Game related keys:** This is a more free section of the configuration, only related to the game project, developpers can add any key as their discretion for the project they want to create.

### Engine keys

As said before the engine related keys are meant to configure the engine environment for the Project.
In this implementation those keys are pretty simple, only detailing the window dimension to create the right window size for the mlx. But 
in future engine implementation, we can add more engine related options. 
Some idea could be:

- **Gravity:** To enable a simulated gravity in the physical part for the project.
- **Camera:** To enable a specific Camera view (2D/3D, On_top, isometric...)
- **Core System:** To enable the built-in core subsystem like audio, network if the dev don't wants to implement them by themself.

The core idea of this configuration was to make highly modulable game engine architecture to let potential developpers to configure and work with the engine how they want.

```python3
class EngineConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dimension: Size = Field(
        default=(1920, 1080),
        description="Window size in pixels: [width, height]")
    available_dimension: dict[str, Size] = Field(
        default_factory=lambda: {
            "720": (1280, 720),
            "1080": (1920, 1080),
            "1440": (2560, 1440),
            "2160": (3840, 2160),
        },
        min_length=1,
        description="Resolutions offered in the options, by name")

```
*EngineConfig Class Definition detailing the minimum needed by the engine to run*

### Game keys

The game keys, present in the config file are meant to be determined by the developpers needs and how they build their games. Those keys in our config file are used to setup the Application variables and Games attribute. But can be totally change, the dev using this engine can add/remove keys depending on what they want to use for their game. 
This is possible by using Inheritence pattern on the **EngineConfig** BaseModel Class provided by the Engine API

```python3
class GameConfig(EngineConfig):
    """ GameConfig Class Declaration, loaded by ConfigLoader in Engine """
    pacgum_points: int = Field(
        default=10, ge=0, le=1000, description="Points for a small pellet")
    super_points: int = Field(
        default=50, ge=0, le=1000, description="Points for pellet power")
    ghost_points: int = Field(
        default=200, ge=0, le=1000, description="Points for ghost")
    lives: int = Field(
        default=3, ge=0, le=10, description="number of live")
    level_time: int = Field(
        default=120, ge=0, le=3600, description="second of level time bonnus")
    extra_life: int = Field(
        default=10000, ge=0, le=1000000, description="score that "
        "give one extra life")
    step_level: int = Field(
        default=3, ge=0, le=100, description="Speed goes up "
        "every step_level levels")
    speed_increase: float = Field(
        default=0.1, ge=0.0, le=1.0, description="increase in speed")
    max_speed: float = Field(
        default=3.0, ge=0.0, le=5.0, description="maximum attainable speed")
    power_duration: float = Field(
        default=10.0, ge=0.0, le=100.0, description="time during power_pellet")
    death_recovery_duration: float = Field(
        default=3.0, ge=0.0, le=10.0, description="time after death")
    max_ghost_combo: int = Field(
        default=3, ge=0, le=10, description="Number of doublings"
        " of ghost_points")
    max_level: int = Field(
        default=10, ge=0, le=100, description="Number of max level possible")
    UP: int = Field(
        default=122, ge=0, le=MAX_KEY_CODE, description="Move up (z)")
    DOWN: int = Field(
        default=115, ge=0, le=MAX_KEY_CODE, description="Move down (s)")
    LEFT: int = Field(
        default=113, ge=0, le=MAX_KEY_CODE, description="Move left (q)")
    RIGHT: int = Field(
        default=100, ge=0, le=MAX_KEY_CODE, description="Move right (d)")

    debug: bool = Field(
        default=False, description="Show the debug information in game")
    
```
*GameConfig Class Definition detailing the variable needed to run the game, inherit from EngineConfig*

### ConfigHandler

The Engine provide an API within the code to access to every key of the configuration, letting the devs to read/write value during the execution of the program.
This is possible with the **ConfigHandler** Class, creating Dictionary like DataStructure hold by the Engine.
Then the dev can read and write in this Class the attribute using the **engine method:**

```python3
    def get_config_key(self, key: str) -> Any:
        """ Return the value stored in the given key from the config """
        return self.__config[key]

    def set_config_key(self, key: str, value: Any) -> Any:
        """ Set the value of a Config key """
        self.__config[key] = value
```
*Engine method to read/write value in the ConfigHandler*

With this implementation design the ConfigHandler can remember the configuration setup by the user between 2 execution.
So if the player setup his control keys, or the screen size the game will remember it and load the exact configuration 
the user setup.

# General Software Architecture

Basically the project contain 2 part:

- **Engine:** Providing an API to build Game Mechanics and Processing Backend Calculation
- **Game:** Which is more related to the Game implementation, rules, Scenes. 

## Engine

The engine main API are:

- **Graphics:** MlxWindow/MlxDisplay to create windows and some helper Class Component to create shape quickly.
- **Clock:** Reference Class from the Engine to create Framerate tick (FPS).
- **Entity:** Entity Abstract Class to create any Entity displayable in a Scene(Player, projectile, AI) with a Pathfinding related Class.
- **InputHandler:** The backend service that register the user input within a Frame.
- **Physics:** Tiny API to create and compute physics related mechanics (Mainly Collision in this project)
- **SceneManager:** the BackEnd API to Manage the different scene and choosing which scene to display.
- **Sprite:** API to read PNG file, and use SpriteSheet objects conveniently.
- **FileManager:** Backend Service to open/read/write file, providing Loader Astract Class to let devs create any desired Loader to any desired purpose.
- **Animation:** API that can handle and manage Animation within the project.
- **Application:** Main Object that represent the Game run by the Engine.
- **Engine:** The Class representing the Engine, used to interact with all the services provided.

## Game

The Game is the direct implementation of the game's mechanics, it contain:
- **GameConfig:** The Class Handlening the needed and changeables variables.
- **GameState:** Main Class containing the State of the Game.
- **Ghost:** Ghost Class Definition and their child (one child per Ghost, 4 in total)
- **Loader:** The Implementation of the Utility Class to read the Config file and create a GameConfig Object.
- **MapGeneration:** The Map Object, Cells and all the logic to create and manipulate the Map.
- **Player:** Player Entity Object Definition
- **Scenes:** Every Scenes definition and logical loop within the game.
- **UI:** Multiple UI Components used within the Game.
- **Behaviour Handler:** Backend System to manage the Behaviour of a Ghost at any State of the Game.
**PacMan:** Application Class representation of the Game.

## Architecture and Design Pattern

With this implementation, the Engine is Component Base Design Architecture. Originally Based on Pygame Engine, it was then derived to this Component Base design which is the main Game Engine design in the Industry (like Unity, Unreal, RPGMaker).

This Design let the Developpers to compose their Entity with different system provided by the Engine. Most of the Class provided by the Engine are Abstract Classes to specify the minimal method needed by the Engine to work with the final implementation of the Game Object.

The main goals of this Engine was:

- **Modularity:** The devs pick their Abstract Object provided by the Engine and compose with it, they can add their system in the way they want. The Goal was to free devs creativity.

- **Game/Engine Separation:** The idea was to find a way to clearly separate the game from it's engine. An Engine that run any Game and not an Engine build for a Game.

### Global Execution Overview

The Engine execution loop is pretty simple.

1) The Application Class represent the game, initialize the gamestate and all the scenes.
2) Give the scenes to the engine SceneManager.
3) The engine will render a frame at a stable framerate with the current holded scene by the scene manager.
4) At each frame Generation the engine will register the inputs for that frame and give it to the scene update method.
5) Update the scene, the game state and game logic and return a frame.
6) Display the frame into the MlxWindow holded by the Engine.
7) loop with step 3

![pacman](docs/PacMandiagram.png)

*Diagram representing the core execution loop*

### Engine

The Engine is the core backend of the project, it holds all the services needed to run the Game and serve as an interface between the application and the resources(loading/writing files, configuration...).

![enginediagram](docs/Enginediagram.png)

*Engine Class representation and the services it holds*

### Scene and SceneManager

The Most important Class of the project are the Scenes Abstract Class. Each Scene are meant to be hold by the SceneManager internal engine API. 

The Scenes will provide the method called by the engine to render and update them properly, It will contain every component object to be display within the scene (UI Component, Entity) and every scene will have an MlxDisplay instance in them to create a Frame to display. 

The SceneManager will hold a Dictionary linking all the Scene instance with a key for easy changes. The render and updated scene are holded in *actual_scene* class attribute.

![scenediagram](docs/SceneDiagram.png)

*Scene Abstract Class and SceneManager Class representation*

### MlxWindow/MlxDisplay

Mlx library was the Graphical API imposed to this project. It is a primitive/low level system that open an instance 
to Vulkan and return just a window with it's frame buffer where we can write directly the pixels value at certain position. 
The MlxWindow and MlxDisplay are two abstraction on top of the Mlx to simplify a lot the screen update process due to the 
not very sophisticated nature of the Mlx.

#### MlxWindow

MlxWindow is the base Class to create a window, it contain the session, the raw mlx pointer, to update and write in the window.
From that window we can create and derive multiple MlxDisplay which are used and hold by each Scene to write in. The MlxWindow will all of the Display register to it for easier screen size update.

#### MlxDisplay

MlxDisplay is Class created for easier drawing/scene rendering convinience and better performance during the execution of the Game. Basically MlxDisplay is a copy of the window frame buffer where it is related to. Each scene hold their instance of MlxDisplay. The display provide a set of method to update/draw/render in it, some utils method to automatically calculate relative position for the scene's component/entities. 

### Entity

One of the main the Class to create movable object in the Game is provided by the Abstract Class Definition that the devs can inherit from to create any Object that contain Graphical and Physical properties.

![entitydiagram](docs/EntityClass.png)

*Entity Abstract Class representing*

This section will detail the Class Composition of the entities of the Project.

#### Player

The Player is the entity class representing obvioulsy representing the Player(PacMan) like others entity it containt a Sprite, AnimationHandler, Position, Velocity, Collider Box. The Main particularity of the Player Object is that it updates it's position by listening to the User Inputs.

#### Ghost

The Ghost is the entity class representing the foundation of all of the Ghosts within the Game. As the Player each ghost will contain Sprites, Animation, Position, velocity and ColliderBox. As the Ghost are not controlled by the User, they will also contain a BehaviourHandler and their respective Behaviour in it.

# Implementation

This section wil detail how the mechanics has been implemented, why they have been made this way, make a deep dive focus on some core functionality and the feature added in the Project.

## Implementation Table

- [Physics, Collision and Velocity](#physics-collision-and-velocity)
- [Maze Generation](#maze-generation)
- [InputHandling and Configuration](#inputHandling-and-configuration)
- [Ghost Behaviour, AI PathFinding and Territory](#ghost-behaviour-ai-pathfinding-and-territory)
- [Movement and Input buffering](#movement-and-input-buffering)
- [Scenes](#scenes-static-layer-and-window-resizing)
- [Sprite and Animation](#sprite-and-animaiton)
- [FileManager and JsonHandler](#filemanager-and-jsonhandler)

## Physics, Collision and Velocity

The Engine provide the barebone for a Physical Engine in it's API. To stay in the bound of the project, the current Engine implementation provide only 2 data structure to handle the physic interaction within the game.

- **Collider:** Collider are shapes representing the entity into a world.

- **Vec2:** Vec2 is a tiny data structure representing a simple 2 dimensionnal Vector and bring their utilities method for more calculation convinience.

With those data structure we can easily represent any object into a physical world and apply different calculation to detect collision.

2 Collider shapes can be created with the Physics API:

- **AABB:** Main collider type used in this project, representing a rectangle box.
- **Circle:** Circle was implemented to represent PacMan in the world, but was layoff during project development in favor of AABB simplicity.

### AABB

In this project AABB was selected for standard collision detection. 
This algorithm was choosen because it is an industry standard way to detect whether 2 shapes are  colliding or a point is in a Shape. And with this simplicity the algorithm is also really fast.

The way it works is by checking whether their corresponding vector overlap between them.

### Why Collision ?

We choose to use Collider for many purpose during the Game, the first obvious purpose is to detect collision between the PacMan and Ghost. 
But it also serve to keep the Player and Ghost in right track and check wheter they can turn or not in the map.
Every walls hold their own Collier shape, so the player cannot run into a wall and stays aligned/centered with the path maze.

### Velocity

Velocity in the Game is pretty straight forward. Like in the real world, we can represent a Physical Object and it's movement with a 
set of Vector and speed (distance / time).

In this project, vectors will be use to represent the direction of the Entity. (Left, Right, Up, Down)
The speed will be express into Cell/frames. 
It is technically, after analysing the dimension pretty accurate and a good way to handle speed in a 2D numerical world.
The Engine simulate the Game one frame at the Time, those has values call delta_time(representing the time between 2 frames).
For the distance the actual base calculation is based on cell instead of pixels. Because of the fact that we can resize the 
the screen dimension during execution, the pixel size of a cell will certainly change and can create some speed issues between
the Window size.

This is why the velocity is base on the cell per frames instead of previously pixel per frames.

## Maze Generation

In this project instead of the original game, the map will be generated randomly between each level,
using the 42-a-maze-ing maze generator.
This can create a maze by giving it a size, a boolean flag and a seed. for example:

```python3
gen = MazeGenerator(size=(5, 5), perfect=False, seed=seed)
gen.generate(seed)
```
*Example of code to Generate a Maze*

This is an example of the w ay to use the maze generator.
The size is pretty straight forward it specify the widht and height of the generated Map.
The perfect Flag is to stipulate if the Maze generated contain one path to the start and end cell 
(during it's generation depending on the algorithm used in the package) or if multiple path can lead to a cell.
The subject ask us to set this flag as False for obvious reason.
The seed is the way we can control the randomness generation. Due to pseudo random nature of the computers,
each seed let us to create the same map for each seed. 

This is important because the subject specified that the first level generated should remain the same between games.

### Map Formatting

After generating a Maze Object with the MazeGenerator with have to work it a bit. 
1) Conversion

First the maze generated is a Sequence of Byte indicating each cells state, where the wall is on
each cells. 

For Graphical representation of the map we choose to convert the Sequence of bit in a way we consider
a cell wall as a cell, so we double the number of tile/cell on the map.

2) Symmetry

Due to the nature of a maze, we didn't find really convenient gameplay wise the randomnes and inconsistency of Maze as a PacMan Map.
To fix this issue we choose to apply a set of transformation to change the chaotic maze into a almost perfectly organized symmetrical map.
To achieve this, firstly make a symmetry on the top horizontal axis of the map, that give us a rectangle shape and then
we end the transformation with a vertical right symmetry transformation. That gives us a symmetric square map.

3) Open the center

The subject specify that PacMan should start each level at the center of the map, to make sure the Player won't
start blocked in a wall, we choose to create a 3x3 square place at the center by setting up the cells at 0 (no wall around).

4) Distribute Sprite and Pellet

After all of this we have almost the physical Map done, they contain all the path and no wall be erased at this point,
so continue by dispatching the right sprite for each wall and dispatching pellet at each walkable cells. The corner cells
will contain an AnimationHandler Object to the animate super pacgum sprite there.

During this iteration on all of the cells, we create collider AABB shape for each wall so now the wall will have some physics
to interact with.

5) NavMesh, Pathfinding Graph

To handle the Ghosts pathfinding we create a NavMesh/Graph containing each cells as Node and their neighbors. This graph
is a dictionnary containing the cell coordonates as key and a MapNode object, representing the cells and it's walkable neighbors.
So the graph is already cached a compile time and can be directly used for A* based Ghost Pathfinding.

## InputHandling and Configuration

The Inputhandler is a DataStrucure that will store every intputs registerd by the Mlx API.
The Object will contain every key code of every pressed key at this unique time then this API can let us read the value needed.

Basically the InputHandler is a hudge Hashset and we ask to the input handler if the corresponding hashset (Release/Hold/Pressed) contain
the desired key.

```python3
```
    def register_hooks(self) -> None:
        self.__register_hooks(self.__window)
        self.__hooks_registered = True
*Capturing the Inputs for a Frame using the Mlx API*

### Configuration and Input

To make the inputs more versatile better to use for the user, we can mix the ConfigHandler API with the action 
of reading a Key in the Input Handler. 
The Goal of this is to storing the desired Control KeyCode for the user and so it can use them in 
the whole project interaction (to move in the menus and move the PacMan with their Keyboard layout)

To achieve this the ConfigHandler, which is a HashMap linking action with a KeyCode, can be read using 
the get_config_key method of the engine with the desired action to return the desired keycode and check if
this keycode is in the InputHandler.

example:
```python3
if input_handler.was_key_pressed(engine.get_config_key("UP")):
    move_player_up()
```

The next feature link with all of this is the OptionScene Key configuration that let change the associated 
action with a desired keycode and at the end of the program, the current ConfigHandler is store in the config file,
so the game remember your key configuration at the next execution.

## Ghost Behaviour, AI PathFinding and Territory

The Ghost Behaviour and their PathFinding is one of the most technical part of the Project.
To stay relatively fidel with the original game, we tried to implement the exact Behaviours
of each ghost of the original game (without emulating the the pathfinding bug of Pinky and Inky).

The base of the PathFinding is pretty simple, as we made a graph representation of the Map during it's creation,
we use a A* based Pathfinding method provided by the engine. We take the Ghost cell coordonates position
and it's target (PacMan grid position for example) and gives it into the A* algorithm that will quickly
compute a path (which is a Sequence of cell coordonates) that the Ghost must follow. 

### Determining the target and Ghost Behaviour

Determining a path from the Ghost position to a target was the easy part, the real complexity comes 
in how we determine the target ? What is the Ghost Behaviour N-State of the Game ?

To achieve this we introduced a BehaviourHandle Class that works almost like 
the SceneManager. Each Ghost will contain his BehaviourHandler, and at each frame generation during 
the update of the Scene and ghost pathfinding computation we will feed the BehaviourHandler with a 
Context Data structure. This Context will contain the GameState, the Ghosts and Player position 
and with all of this the behaviour handler will select the right behaviour and compute the right target.

```python3
@dataclass(frozen=True)
class BehaviourContext:
    ghost: Ghost
    actual_map: Map
    player: Player | None = None
    game_state: GameState | None = None
    ghosts: Mapping[str, Ghost] | None = None
```
*BehaviourContext DataClass Definition to calculate the target*

![behaviourdiagram](docs/BehaviourDiagram.png)

*Behaviour Diagram to illustrate how it works*

With this system we can now register multiple Behviour for each Ghost:

- **ChaseBehaviour:** Each ghost has it's proper Chasing behaviour, (target directly PacMan position or more complex one like Inky)
- **FleaBehaviour:** Flea Behaviour is more complex, in this state, the ghost will try to join his territory and roam around it,
if the player is too close to the ghost, the ghost will target a cell that is far from PacMan.
- **RoamingBehaviour:** In this State the Ghost will go to their territory and after that, compute random target cell position
so they don't stuck in place (those cells are part of a 'territory' sub-graph from the MapGraph)
- **Eatenbehaviour:** This is the Behaviour when the Ghost has been eaten by PacMan, they will join their origin corner cell 
and wait for 3 sec before passing in chasing mode. During the travel, the path is compute using the A* with **euclidian heuristic** to 
bypass all the walls.

### Ghost territory and RoamingBehaviour

The Ghost territory is a special sub-graph of the original map graph containing only cells that are around the ghost origin corner cell.
The goal of this sub-graph is to avoid making the Ghost fully static at a corner of the map when they are not chasing PacMan. This sub-graph is built
at Ghost initialization time, taking an origin cell (usually the Ghost origin cell) and a max_distance to limit the territory size.

During Roaming Behaviour the Ghost, if in their own territory, will pick a random cell coordonates from their territory graph and use it as a target.

## Movement and Input Buffering

The way of making the movement are little bit more sophisticate than we can expect. The goal in this project was having 'smooth' movement of entities
around the map, not a tile by tile sequence and making sure that all entities (Player and Ghost) stay aligned with center of their corridor.
That's why we used to calculate velocity and add collider box to the wall.

The velocity serve to displace their world position of X-pixels each time a frame is generated to make their movement smooth.

### Ghost Movement

During their move the ghost will check and compare their world position with their next pathing cell center, this is used to make them always
aligned with the corridor, they can't change their direction if it is blocked by a Wall collider. The program will check if they are trying 
to go out of the center of their respective corridor and block if it's the case. They pass to the next pathing target cell when they reached the 
center of the current aimed cell.

### Player Movement

The Player movement follow the same logic as the ghost but has tiny tricky mechanics. As the Ghost, the Player must stay aligned with it's respective corrifor by checking the if it can collide or not with the wall around and checking if it's world position is always in the tolerance bound. This lead to 
a GamePlay issue for the user, theorically with those rules the user must change direction in a tiny window of time, when PacMan is at the exact center 
of a tile.

To resolve this issue, we follow the same solution as the original game and other modern game in the industry, we bring **Input Buffering mecanics**.
Input buffering is when the program receive an action by the user, but due to certain circumstance (collision, or crowd control effect) can't achieve it
then the program will store the desired input in a buffer and wait the exact moment when he can make the action to execute it. 
In our case, this is when the player want to change direction but pacman is blocked by wall or is not center with the cell, then the program will store
the desired direction and keep advancing PacMan in the current direction until it is possible make him change direction.

## Scenes, Static Layer and Window Resizing

As intended by the subject, the game must contain multiple scene in it (MainMenu, Instruction, GameScene...). We saw before that each scene 
are holded by the scene manager that will render and update the right scene at the right GameState. But what is a Scene ?

A Scene is a Class that will be linked to an MlxDisplay to write in it and send a whole final frame directly to their corresponding Window. It 
will hold a corresponding logic loop that will be updated by listening the input_handler. So each as it's purpose, it's behaviour and it's way 
to be updated. They will hold their corresponding UI component, Entity and Object. 

List of the Project Scenes:

- **MainScene:** The MainScene will be the first scene where the user will start. It works as a Hub and can access to other scene from it.
- **ModeScene:** ModeScene is the Scene before Starting a game, the user can choose their GameMode and start a Game from it.
- **MapScene:** MapScene is the most sophisticated scene, it is where all the game loop will occur.
- **ScoreScene:** ScoreScene is where the User can check the actual leaderboard of the Game, each GameMode has it's own leaderboard.
- **OptionScene:** Option Scene is the scene where the user can configure his control key, it's screen size and toggle the debug mode.
- **InstructionScene:** InstructionScene display the controls for the user and GameRule to play the game.
- **CheatScene:** Cheat scene is the scene only accessible in debug mode, where the user can activate some cheats.
- **EndLevelScene:** EndLevelScene is a accessible after finishing a Level, it will calculate and display the bonus point for the Player.
- **GameOverScene/VictoryScene:** GameOverScene and VictoryScene are the scene display when the player finish the game or lose the game, only the message change and the player can register his score from it if cheatmode has not been activated.

![scenenetworkdiagram](docs/SceneNetworkDiagram.png)

*Scene Network representation within the project*

### Static Layer and Dirty Region

To improve the performance during scene rendering pipeline as been set to not recreate the whole frame entierly. This 
achieve by the static layer which is a snapshot of the whole frame with the objects that won't move or change their 
graphical representation between frames (typically walls, ground in map, title in other scenes and some UI component).

With this snapshot of the scene cached, we can create what is called 'dirty region', which are region that has been modified
between frames and need to be regenerated with the static Layer. Those dirty region are stored in a Stack data structure during update
of scene object and when the rendering arrive, the scene will automatically restore the region pixel bound with the static layer. 
This is the main gain of performance at frame generation. 

### Window resizing

The User can resize the window during execution from the OptionScene. Unfortunately the Mlx API doesn't provide any method to make it easily,
the Vulkan Session spawned by the Mlx is set in a way that the window cannot be resized so we countered the issue by creating a new window.

To achieve this, the MlxWindow store a list of all their child MlxDisplay, when the Application ask for a resolution_change action,
the engine will:
1) Create a new window to check if there is enough memory to allocate a new frame buffer.
2) Recreate a new MlxDisplay instance from the new window for each current MlxDisplay.
3) Destroy the current window and replace it by the new window.
4) Rebuild every static layer from each scene, update the Entities/UI size, speed, position.

This action is highly intensive and can be improve but it works.

## Sprite and Animation

The Game come with Sprites that has been made by hand using Aseprite software to feel a bit unique
and keeping original game ambiance. The engine provide a way to create and handle Sprite and SpriteSheet
object.

Aseprite Software create a linked Json with a Spritesheet to tell to the engines(Godot, Unity, Unreal, Bevy...) how to read 
the spritesheed, how many frame/sprite are contained in the spritesheet and what are their position, size in the spritesheet.
So to validate a SpriteSheet from Aseprite the corresponding Loader (SpriteLoader) create a AsepriteMetadata BaseModel that will
validate or not the sprite_metadata.json file corresponding with the Spritesheet.

To read the Spritesheet we use the Mlx API that provide a method to load and parse a PNG file, with this object we make a copy of the byte,
representing the image into a Sprite object. If the Sprite comes from a SpriteSheet, the Sprite object will be created using the aseprite 
metadata to copy the right byte corresponding to the right sprite in the spritesheet, returning a Sprite Object. 

The Spritesheet provide different way to extract a sprite from it, extract directly by specifying the position and size of the desired 
sprite or using the tags name with the AsepriteMetadata corresponding to the spritesheet. 

When the sprite has been extract, we can call the draw method to directly draw the sprite bytes at the right position in the MlxDisplay.

### Animation

With those Sprite implementation and the strength of Aseprite metadata file, we can easily create a AnimationHandler. 
An Animation Object is a list of SpriteFrame object which are just sprite with a related time attribute. With delta time,
that measure the time between two frames we can calculate the elapsed time to match the Animation Framerate and then 
draw the current holded Sprite into the MlxDisplay at the desired position.

Some Entity can have multiple Animation depending on the GameState, to make it more convinient we implemented a 
AnimationHandler that will hold like BehaviourHandler, multiple Animation Object and set the right animation to run
for the right GameState. Those Animation can be set using key to select the right animation to run.

## FileManager and JsonHandler

The FileManager is the backend service of the engine that will load the desired resources.
It works as an Interface design patter, taking Loader Abstract Class Instances and run their load/store method.
This Design has been made for the Engine Modularity in mind, so for others project, devs can write their own 
loader for their own file and loading/storing method conveniently.

The Loader Object is a simple abstract Class with 2 abstract methods, load and store, when creating an 
instance of that class the file path must be provide.

### JsonHandler

As intended in the subject a special JsonHandler has been implemented to read json file with comments in it.
This comes with another constraint we had, it's the modification of the config.file to register the user configuration.

- **load:** The JsonHandler will read the file and store it's content in it, and will read character by character the 
file string and will recursively call the right function to parse the object opening char (List, Dict, Comment) and store 
the value in the corresponding data structure.
- **writing:** Writing is more tricky as we have to preserve the file comments and being able to modify some value. So the process is made in 2 times,
first we read the actual file like load method using the parser, we rewrite each new value to their corresponding key. Some rules strict because how hard it is to find the right way, so we don't authorize comments on key/value line, comments can only be on their reserved line.

# HighScore

The HighScore system is pretty simple, we tried to make the game feel like an arcade game like the original games. The score is constently display at the top of the screen and follow the player achievement.

The way we implements is, is that the player score is constently hold by the gamestate instance of the game and increment it with right amount of points each time.

## Multiple Points origin

We implemented multiple ways for the player to implement points during the game. 

Those multiple implementation are meant to guide the player to play in a certain way, forcing the player to takes some risk
by eating ghosts to increase their combo count, tell the player to finish the level the fastest possible to get bonus time points,
and granting the player with bonuses for not being eaten and recolting points with the milestone system.

point source table:

| action | points earned | description |
|:------:|:-------------:|:-----------|
| eat ghost | 200 pts | Gain 200 points when eating a ghost |
| combo  | pts*2    | Gained points when eating ghost are multiple by 2 |
| pellets | 10 pts    | each pellet gives 10 points |
| power pellets | 50 pts | eating a power pellets gives 50 pts |
| bonus time | 10pts/sec | if player finish below 2min gain bonus pts |
| millestone | 2000 pts | gain if player reach milestone and has extra life |

### Milestone System

when the player accumulate 10000 points he gains one bonus life, to achieve this correctly within the whole game we implemented a milestone system for easier tracking convenience.

A Milestone will always be a multiple of 10000 so even when the player earns 20000 or more, the player will gain their respective milestone bonus.

### Combo

Combo are multiplier of earned points each time PacMan eat a Ghost. For each combo chain (max: 4) the points will be multiply by 2.

### Bonus Time

The standard time to finish a level is 2min, if the player finish the level before this threshold it will convert the remaining time (in seconds) into 
point, 10 points per seconds. 

# Project Management

This project was a group project and by the size of the project we had to organize the task needed for this project.
The goal was to implement some more professional/industry oriented preoject management system. 

## CI/CD Pipeline

A CI/CD automated pipeline has been integrated to the git repository to avoid the devs to push 
some broken code on the repository. Using GitHub actions and Pull Request validation to be sure,
everyone has an idea of what new feature has been added to the project. 

The Github actions were configure to evaluate if the Pull Request will break remote code or not,
with a lot of automated test for each feature (around 400 tests at the end of the project) and 
checking if the code pushed on the repo follow the norm of the project.

- 400 tests for the entire projects for PR Validation
- checks are made for python3 and python3.11
- Automative Norm Check (mypy and flake8)
- Human Validation on Pull Request

## Git Branching

For better development organization we tried to maximize the utilization of git. In the previous section we talk about
the CI/CD Pipeline, the git branching comes as a complement to this by forcing the devs to create one branch per feature,
minimizing merge issues. Separation of Main branch and Dev branch has been set configure to reject any push without,
authorization and validation, keeping the remote repository always clean functional.

In addition to this, strict naming rules where setup for naming branch for better clarity in the project advancement.

Finally, to complete everything above a system of issue has been set at the end of the project, so every devs could have 
a view of what remaining feature have to be implemented and what bug must be fix. To resolve an issue, the branch naming
convention must be follow, naming the branch with the name of the corresponding issue.

## Contribution Markdown

Inspired by many open source project, a Contribution Markdown file as been created, specifying every rules, configuration,
setup and how to contribute to the project. Using the github feature to display the contributing markdown file the same way as 
the readme at the main page of the repository.

The Contribution Markdown file contains a tutorial and the git command to execute to setup the right branch on the devs local
machine and which requirements.txt file to use for development works and how to setup the virtual environment needed to 
contribute to the project.

## Task Dispatch


| Task |melschmi|lebeyssa|
|:----|:------:|:------:|
|Engine| X | |
|Ghost| X | |
|Player| X | |
|MapGeneration| | X |
|GameState| | X |
|UI| X | X |
|JsonHandler| | X |
|Scenes| X | X |


# Resources

Here is some resources that has been during the conception of the game and can clarify some concepts use within it:
- [Data Oriented Design](https://www.youtube.com/watch?v=WwkuAqObplU) very usefull video about how modern games engine organize data for performance
- [ECS](https://en.wikipedia.org/wiki/Entity_component_system) Wiki page presentation on the ECS architecture for Game Engine
- The Engine architecture and functionality are mostly inspired by [Pygame](https://www.pygame.org/docs/)
- [Article](https://dev.to/pvsdev/game-part-14-game-engine-architectures-43i6) on Game Engine Architecture
- [NavMesh](https://www.youtube.com/watch?v=FgT-ja_U3tY) presentation video in videogames
- [Pathfinding](https://www.youtube.com/watch?v=m5FP8neWpgg) in video games
- [AABB](https://zestedesavoir.com/tutoriels/2835/theorie-des-collisions/collisions-en-2d/formes-simples/) Collision Detection tutorial
- [AABB](https://www.youtube.com/watch?v=1tOtv4bouuA) Collision Detection video
- [PacMan wiki](https://pacman.fandom.com/wiki/Ghost_(species)) has a lot resources on how the original games works 
- [This video](https://www.youtube.com/watch?v=ataGotQ7ir8) detail the Ghost behaviours within the original Game
- [Diagram Services](https://app.diagrams.net/) for the readme 
- [Aseprite](https://aseprite.org/) Software to create sprite and animation

AI disclosure:

AI has been used with Opencode (ChatGPT6.1 Luna) for:
- Implementation reasoning
- Norm
- Docstring generation
- test writing  
- debug session
