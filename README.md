# Flappy Heavy

Flappy Bird inside the Team Fortress 2 HUD, playable while you wait to respawn. No plugins or external programs! The whole game is material proxies, and the flap button is a water rendering command. (Shoutout KNISH! see credits)

![Playing Flappy Heavy while waiting to respawn](images/gameplay.gif)

[Full clip with sound](images/gameplay.mp4)

## Install

You need a custom HUD that has its own `resource/ui/spectator.res`.

1. Back up your HUD.
2. Copy the contents of `hud/` into your HUD's folder, for example `tf/custom/yourhud/`.
3. Add this as the first line of your HUD's `resource/ui/spectator.res`:

   ```
   #base "flappy.res"
   ```

4. Add this to `tf/cfg/autoexec.cfg` (with mastercomfig, `tf/cfg/overrides/autoexec.cfg`):

   ```
   exec flappy_heavy
   ```

5. Restart TF2.

`flappy_heavy.cfg` binds W. If you already use a W script such as null movement, follow the note in that file so it doesn't replace yours. If a class config rebinds W, run the `exec` line after it.

The game sits left of centre. To move it, change `xpos` and `ypos` of `FlappyHeavy` in `flappy.res`. The default fits 16:9 and wider.

## Play

Die, then press W to start and W again to flap. It should pause when you respawn and continue the next time you die. The best score is kept in memory only.

## How it works

1. **Input.** Each W press runs `r_cheapwaterstart` with the next number from 1001 to 1004. It is meant to set where water switches to its cheaper look.
2. **Getting it onto the HUD.** The `WaterLOD` material proxy copies that distance into a material variable. HUD images can use it too. Any change counts as one flap.
3. **Memory.** Material variables keep their value between frames, so a material can store position, speed and score.
4. **Game logic.** About 60 proxies (`Add`, `Multiply`, `LessOrEqual` and so on) do the gravity, pipes, collisions and scoring every frame.
5. **Drawing.** `TextureTransform` slides each texture to where the maths says it should be.

Materials can't share variables, so the Heavy, the pipes, the title and each score digit all run their own copy of the game. They stay in step because they get the same clock and the same input.

## Known limits

- It changes the cheap water distance while you play, so water may look slightly different on some maps.
- It has been played on one setup: a modified ToonHUD at 5120x1440. This standalone package uses a different font, position and bind, and hasn't been tested on other HUDs.
- Scores show two digits.

## Changing the game

Gravity, flap strength, gap size and speed are at the top of `tools/build.py`.

```
pip install pillow numpy
python tools/build.py
python tools/sim.py
```

`build.py` regenerates the materials and textures. `sim.py` has a bot play them outside TF2, and `--gif` re-renders the preview.

![The bot playing in the simulator](images/preview.gif)

## Uninstall

Remove the `#base` line and the `exec` line, then set W back with `bind w +forward`.

## Credits

The trick of reading water distances from HUD materials came from [KNISH](https://www.youtube.com/@KnishG). The game was built with Claude.

Team Fortress 2 belongs to Valve. This is an unofficial fan project with original artwork and is not affiliated with Valve.
