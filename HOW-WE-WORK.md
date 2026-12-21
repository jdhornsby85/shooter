# How We Work on Shooter

A plain-language guide to how this game gets built: the tools, where files live, and the steps for each kind of task.
You can also paste this file into any AI chat (Claude, GPT, etc.) so it understands the project right away.

> **Keep this file up to date.** Whenever something about how we work changes (a new tool, a new folder, a new rule, a new feature in the game), add it here. Then any AI you hand this file to stays current.
> AIs: if you change how the project works, update this file in the same commit.

---

## The project

- **Game:** a first-person shooter that loosely resembles the play patterns of Destiny, with our own world and art.
- **Engine:** Unreal Engine 5.9, **Blueprints** (no C++ yet).
- **Project folder:** `C:\Workspaces\shooter\` (`shooter.uproject`, made from the First Person template)
- **Backup:** GitHub at https://github.com/jdhornsby85/shooter (private), using Git + Git LFS
- **PC:** i7, 32 GB DDR5, RTX 3070 Ti

### What's in the game so far
- Pistol (semi-auto, key **1**, 20 body damage and 40 on a critical hit) and assault rifle (full-auto, key **2**)
- Enemy health in Sunreach is 75 for Thornback and Whiptail, 100 for Vesper and 1,000 for Paul. BP_Enemy defaults to 100 HP and handles hit reactions and death. Die snapshots directly attached actors, binds socketed parts to the matching skeletal bones with KeepWorld, and sets their five-second lifespan before ragdoll starts so heads, shells and legs disappear with the body. Root-mounted headshot zones handle their own removal.
- Right mouse button aims down sights with a red dot; there's a spread reticle and no hip-fire crosshair
- **Weapon swaps** use keys 1 and 2. BP_FirstPersonCharacter.EquipWeapon equips Slate immediately at spawn. Changing slots lowers the weapon for 0.24 seconds, switches in DrawWeapon and raises the next one for 0.32 seconds. PoseSwap moves and rotates the weapon and its hand targets. FinishWeaponSwap clears PendingWeapon at 0.56 seconds. The same slot and extra swap presses are ignored. Swapping stops automatic fire and cancels reloads without refilling. Press fire or R after the draw. Held aim resumes automatically. BPC_Recoil checks the FinishWeaponSwap timer before applying weapon rotation.
- **Kinetic Rifle Mk II** is on slot **2**. The `RifleMesh` component in `BP_AssaultRifle` uses `/Game/Weapons/KineticRifleMk2/SM_Mk2Receiver`. The Mk II has a curved vented handguard and an open red-dot sight with straight sides and an arched top. The rifle and sight use dedicated material instances in `/Game/Weapons/KineticRifleMk2/Materials/` for the ivory shell, orange trim, burnt-orange grip and stock, and cyan lights. The original rifle retains its own materials. The matte black `ReflexSight` is a separate static mesh component attached to `RifleMesh` at (6, 0, 13.3) cm. Reimport SM_Mk2Receiver, SM_Mk2Magazine and SM_Mk2Reflex from the Blender generator. SM_KineticRifleMk2 is the older combined mesh. The sight uses `MI_Mk2_OpticBlack` and shares the glass and lights. Hide the separate sight if reverting to a mesh with an integrated optic.
- The Mk II rear LED in `BP_AssaultRifle` starts at `30/30`. Each `OnShotFired` decrements `DisplayRounds`. Fire checks DisplayRounds and the FinishReload timer before invoking parent Fire. At zero the Mk II automatically starts a two-second reload. Holding fire resumes shooting when the reload finishes. Press **R** to reload early. Firing after an interrupted empty reload starts it again. AnimateReload uses the same two-second timeline for manual and automatic reloads. The support hand takes the magazine out of view, returns with it along a different path, then taps the baseplate at 1.62 seconds before returning to the foregrip. The same ReloadMagazine mesh represents both magazines. Switching weapons cancels the reload. Reserve magazines are unlimited. The `CounterPanel` and `RoundsLED` components sit in the beveled recess modeled into the rear rail bracket on `RifleMesh` and use `M_RoundsLED` for the digits.
- Sunreach performance settings are local to this map. The unbound Sunreach lighting post-process volume disables dynamic global illumination and uses screen-space reflections. Skylight intensity is 2.1. To restore the previous lighting, disable the volume and set Skylight intensity to 1.25. Other levels still use the project defaults.
- **Headshots and damage numbers** use BP_HeadZone and BP_DamageNumber under /Game/Shooter/Effects. Keep the tagged CriticalHead actor attached to the character root when duplicating Vesper, Whiptail or Thornback. Each sphere is aligned to the idle head and blocks Visibility traces. It passes double damage to the parent. BP_Enemy shows the incoming hit value for 0.78 seconds, yellow for critical hits and white for normal hits. Paul has no critical zone. Set Health and MaxHealth together on the enemy Blueprint defaults.
- **Whiptail** is a stationary scorpion left of Thornback in Sunreach. BP_Whiptail has 75 HP and a separate double-damage head zone. Duplicate it with WhiptailBody on spine_03, WhiptailLegs on pelvis and Whiptail head on the character root. The meshes are tilted to fit the hillside. Check foot placement in Play after moving. Art/Whiptail/build.py generates both FBX files. Use vertex color Replace and M_Whiptail.
- **Vesper** is a stationary humanoid with amber compound eyes about 6 m ahead and right of the Sunreach spawn. BP_Vesper uses 100 HP and inherits hit reaction and ragdoll death from BP_Enemy. Duplicate the placed actor with its Vesper compound eyes attachment. BP_Vesper explicitly attaches SM_VesperHead to the skeletal head bone at BeginPlay and applies its reference rotation. The visual has NoCollision. A socket name on the capsule alone will leave the head behind during ragdoll. The skeletal mesh handles body shots. MI_VesperArmor tints the mannequin. Art/Vesper/build.py exports the head for M_Vesper with vertex color import set to Replace.
- **Paul** is a stationary giant stag beetle about 23 m to the left of the Sunreach spawn. BP_Paul uses 1,000 HP and inherits ragdoll death from BP_Enemy. The placed actor uses scale 6.4 and a 55 cm unscaled capsule radius. Duplicate Paul together with PaulBody (SM_Paul on spine_03) and PaulLegs (SM_PaulLegs on pelvis). Their offsets fit this slope and idle animation. Check foot placement in Play when moving them. The capsule handles body hits. Art/Paul/build.py exports both meshes. Use vertex color Replace and M_Paul.
- **Thornback** is one stationary insect enemy about 8 m ahead of the Sunreach spawn. The placed actor uses uniform scale 2.0, with a 68 cm capsule radius and 176 cm half-height. Both attached meshes inherit that scale. BP_Thornback uses 75 HP and inherits hit reaction and ragdoll from BP_Enemy. Its level instance uses the hidden character mesh with bone updates enabled. Duplicate the whole assembly including the two movable NoCollision mesh actors attached to spine_03 (ThornbackShell) and pelvis (ThornbackLegs). The character capsule handles body hits. The outer limbs have no independent hitboxes. Art/Thornback/build.py generates both FBX files in Blender 5.3. Reimport with vertex colors set to Replace and use M_Sunreach.
- **Sunreach** is a separate outdoor level. Open /Game/Sunreach/Lvl_Sunreach and press Play. It uses the project game mode and leaves the default map unchanged. There are 130 individually placed Windbough trees and three shallow lakes. Lakes and Meadow use the NoCollision profile so players walk on Uplands beneath them. Water is visual only. Art/Sunreach/build.py runs in Blender 5.3 background mode and regenerates the FBX meshes and groves.json in that folder. Reimport meshes with vertex colors set to Replace. Tree positions in groves.json are in metres with yaw in degrees and uniform scale. Reimporting meshes leaves placed actors in their existing positions.
- **Recoil** uses BPC_Recoil on both weapons. OnShotFired calls Kick with pitch, side drift and visual muzzle rise. Slate uses 56, 9, 345 and the Mk II uses 31, 7, 110. The camera spring settles at rate 13 and the weapon at 28. Aim-down-sights impulse is 58% at zero lateral offset. The upward cap is 79.98 degrees to match the 80-degree camera limit. Recheck it if camera limits change.
- **Headshot sound** plays once on the yellow critical branch of BP_DamageNumber.ShowHit, including lethal shots. Art/Audio/HitFeedback/headshot.py renders SW_Headshot. Keep the short cue inline in /Game/Shooter/Audio/HitFeedback to avoid streaming delay.
- **Gunshot audio** plays once per accepted shot in OnShotFired on BP_Pistol and BP_AssaultRifle. Both use PlaySound2D with pitch randomized from 0.96 to 1.04. Volume multipliers are 0.52 for Slate and 0.38 for the Mk II. Art/Audio/Gunshots/synthesize.py generates the original stereo WAV files with Python 3. Reimport SW_SlateShot and SW_MkIIShot in /Game/Shooter/Audio/Gunshots after changes.
- **Reload audio** uses SW_MagRelease, SW_MagInsert and SW_MagSeat in /Game/Shooter/Audio/MagSounds. The pistol and rifle start separate one-shot timers with each reload and clear them on reset. The Mk II adds a lower-pitched seating tap. Art/Audio/MagSounds/reload.py generates the WAV files.
- **Slate** is the starting pistol on slot 1. BP_Pistol hides the placeholder and uses SlateMesh with SM_SlateFrame and an attached SlateMagazine with SM_SlateMagazine in /Game/Weapons/SlatePistol. The first-person animation Blueprint ABP_FP_Copy uses both weapons' RightHandGrip and LeftHandGrip targets. On Slate, keep RightHandGrip on SlateMesh and LeftHandGrip on SlateMagazine so the support arm follows the magazine out and back. The reload lifts the frame to (48, 14, -1) cm relative to the camera. At BeginPlay the first-person mesh overrides Head Cutout to 10 to keep the wrist visible while aiming. RoundsInMag starts at 8 and drops only on accepted shots. Press R or run empty for a 1.5-second reload. Switching cancels it. Reserve magazines are unlimited. AimOffset is (24, 0, -0.65) cm for the low open sights. Art/Weapons/SlatePistol contains build.py, the editable Blender scene, the preview and the FBX. Reimport the frame and magazine separately, preserving the M_Slate material assignments. SM_SlatePistol is the combined reference mesh. The earlier Kinetic Pistol is a separate design.
- **Kinetic Pistol** is made in Blender but not imported into Unreal yet

---

## The tools and how they connect

| Tool | What it does | How the AI talks to it |
|---|---|---|
| **Unreal Engine 5.9** | The game itself | Unreal MCP plugin at `http://127.0.0.1:8000/mcp` (the `.mcp.json` in the project folder) |
| **Claude Code in a terminal** | The AI that can actually change Unreal | Runs inside the project folder, so it sees the Unreal MCP |
| **Claude app (chat)** | Planning, questions, writing prompt files, Blender scripts | Cannot touch Unreal directly; it hands work to the terminal Claude |
| **Blender 5.3** | Making 3D models (guns, props) | Blender MCP add-on on port `9876`, or Python scripts run in the background |
| **Git / GitHub** | Saves and backs up every step | `git` commands; big files go through Git LFS |

**Unreal must be open** with the project loaded before asking the AI to change anything in it.

---

## Where files go

| What | Where |
|---|---|
| Blender source files, scripts, FBX exports, previews | `Art\Weapons\<Name>\` (for example `Art\Weapons\KineticRifle\`) |
| Imported Unreal assets | `Content\Weapons\<Name>\` (seen in Unreal as `/Game/Weapons/<Name>/`) |
| Prompt files for the Unreal AI | `Scripts\prompts\<name>.md` |
| Launcher script | `Scripts\ask-claude.ps1` |

**Golden rule:** never move or rename `.uasset` files in File Explorer. Move them only in Unreal's **Content Browser**, then right-click the folder and choose **Fix Up Redirectors**.

---

## How to ask the AI to change the game

1. **Open Unreal** with the shooter project.
2. **Write the request** as a file in `Scripts\prompts\`, for example `Scripts\prompts\reload.md`. The chat Claude can write it for you.
3. **Run it** in PowerShell:
   ```powershell
   & C:\Workspaces\shooter\Scripts\ask-claude.ps1 reload
   ```
   (Use the file's name without `.md`. Run it with no name to see the list.)
4. **Approve its steps** in the terminal:
   - **1 (Yes):** use this for anything that changes files or Unreal. Read what it's about to do first.
   - **2 (don't ask again):** fine for read-only commands like `git status` or `ls`.
   - **Avoid "switch to auto mode"** for project changes.
5. **Press Play** in Unreal to test it.
6. If something looks wrong, **take a screenshot** and show it to the AI.

Every prompt file should say:
- commit to Git **before** and **after** the change
- **do not push** to GitHub unless I ask
- explain each step, and report failures instead of guessing

---

## How a new weapon or model gets made

1. **Describe it**, for example "a futuristic rifle that fires real bullets, not lasers."
2. The AI writes a **Blender Python script** (`make_<name>.py`) that builds the model and saves:
   - `<Name>.blend` (editable in Blender)
   - `SM_<Name>.fbx` (the file Unreal imports)
   - `preview.png` (a picture to check it)
3. **Check the preview.** Ask for changes until it looks right.
4. **Model rules** so it drops straight into Unreal:
   - real-world size, in meters
   - barrel points along **+X**, up is **+Z**
   - origin (pivot) at the **top of the grip**, where the hand holds it
   - material slots: `M_Shell, M_Frame, M_Polymer, M_Accent, M_Inset, M_Brass, M_Copper, M_Glow, M_Glass`
5. **Import it into Unreal** using a prompt file (see the section above): replace the placeholder mesh, place it in the hands, line up the sights, move the muzzle point, and add brass ejection.

To look at a model yourself, open the `.blend` file in Blender. Press **Numpad .** to zoom to it, and switch the viewport to **Material Preview**.

---

## Saving and backing up (Git)

- **Commit** = a save point on this PC. Do one before and after every change.
- **Push** = upload to GitHub. Do it when things work:
  ```powershell
  cd C:\Workspaces\shooter
  git push
  ```
- **Check what changed:**
  ```powershell
  git status
  ```
- **Only one AI edits the project at a time** (Claude **or** GPT, not both). Commit before switching.

---

## Saving AI usage

- Start a **new chat** for a new topic. Long chats cost more per message.
- Use a smaller model (Sonnet or Haiku) for simple questions.
- The terminal Claude uses the same Claude Pro limit as the chat.
- Put several requests in one message.

---

## Safety habits

- Unreal MCP and Blender MCP stay on **localhost only**. Leave "Additional Allowed Origins" empty.
- Never let the AI push to GitHub, accept terms, or enter passwords for you.
- Download apps only from the official site (for example, ChatGPT from **chatgpt.com/download**, not ad links).
