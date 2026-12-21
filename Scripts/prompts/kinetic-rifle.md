Using the unreal-mcp tools, put my new rifle model into the player character's hands, replacing the assault rifle's placeholder visuals.

The model is at: C:\Workspaces\shooter\Art\Weapons\KineticRifle\SM_KineticRifle.fbx
- It is a static mesh, real-world size (about 1 m long), barrel pointing along +X, up is +Z, origin at the top of the pistol grip (where the right hand holds it).
- It has these material slots: M_Shell, M_Frame, M_Polymer, M_Accent, M_Inset, M_Brass, M_Copper, M_Glow (emissive cyan), M_Glass (translucent).

Steps:
1. Commit the current state with git before changing anything.
2. Import the FBX into /Game/Weapons/KineticRifle/ as a static mesh with its materials. Check its size and orientation in the editor and fix the import rotation/scale if needed.
3. Replace the assault rifle's placeholder mesh with SM_KineticRifle, both in first person and anywhere else the rifle is shown. Keep the pistol as it is.
4. Position it so it sits in the hands naturally: grip in the right hand, barrel pointing where the player aims. Take viewport/screenshots during play to check it and adjust.
5. Line up aim-down-sights with the red-dot sight on top of the rifle (the glass panel just in front of the small glow emitter), so the red dot sits where the bullets go.
6. Move the muzzle flash / bullet spawn point to the end of the muzzle brake (the front tip of the barrel).
7. Make it clearly fire real bullets: eject a small brass casing from the ejection port on the right side when firing, if that isn't too complex.
8. Save everything, tell me how to test it, then commit with a short description. Do not push to GitHub unless I ask.

Explain each step briefly as you go, since I'm new to Unreal. If something fails, tell me rather than guessing.
