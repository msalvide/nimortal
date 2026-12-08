## 1. Discrepancies between the preliminary documents and the implementation

D1. Let’s define the counting direction as being from the camera toward the temple. The extra vase has already been removed from the main scene.
D2. Correct.
D3. Correct. The `deleteButton` removes the vases. To select or deselect a vase, you click on it.
D4. Correct. The `randomButton` acts as a toggle. I believe it is appropriate for it to function that way.
D5. Correct. I was mistaken when I said that the `quitButton` returned the user to the game from the `finalScene`.
D6. I commented out the lines of code that made the `resultLabel` visible. These labels will likely be removed in future versions of the code.
D7. Correct.
D8. Correct. Everything related to the `settingButton` still needs to be implemented.
D9. Apologies, that was a mistake. That statement refers to a completely different project, not `Nimortal`.
D10. I have added the Blender files to the project—specifically, in a `Blender` folder located in the project root.
D11. I updated the project name to `Nimortal` within the Godot project settings.
D12. Correct.

B1. I have fixed the issue. In the Godot editor, within the `vase.tscn` scene, I enabled the "Local to Scene" option under "Resource" in the "Inspector" panel for the `vaseFatuo` node.
B2. The extra vase has been removed from `main.tscn`.
B3. Correct. That crash has not yet been fixed.
B4. This issue also remains unresolved.
B5. Unresolved.
B6. Unresolved.
B7. Unresolved.
B8. Fixed. The files are now: `exitNormal`, `exitPressed`, and `exitDisabled`.
B9. Unresolved. I replaced the vase mesh with a new "low_poly" version. I also added a new scene, `vase_alternative.tscn`, as an alternative to `vase.tscn`. `vase_alternative.tscn` uses a shader for the "fire" on the vases. It is not instantiated in the main scene, but it can be run independently. Visually, I find the effect achieved with the `GPUParticles3D` node much more appealing, but we will likely have to settle for using a shader instead.
B10. Not resolved.
B11. Not resolved.
B12. Not resolved.
B13. Not resolved.
B14. Not resolved.
B15. Not resolved.
B16. Not resolved.
B17. Not resolved.
B18. I removed some `print` statements, but left others in temporarily.
B19. I removed some unused resources from the project; I am not sure if I removed all the unused resources.
B20. Not resolved. As I mentioned, these labels will likely be modified or removed in future versions of the code.
B21. Correct. I am not sure how this affects the project.

## 4. Open questions for the project owner
1. The extra vase was there for position and scale testing. It has already been removed from `main.tscn`.
2. From the camera's perspective.
3. The `deleteButton` removes the vessels.
4. No. I think it is better as it is—a toggle that can be enabled or disabled. Its effects take place when the game is reset.
5. I am not entirely sure about this. In the final scene, I believe it would be best to use the `quitButton` to exit the app, while the `resetButton` should return the game to its initial screen—this way, the user has both options available within that final scene.
6. No. We will look into ways to modify or replace these labels later on.
7. Yes, it is intentional. I do not believe the final scene can be handled simply by playing a video. This is the current solution for the app, but we will remain open to other alternatives.

### 5.1 Correctness
1. Done.
2. Done.
3. Undone.
4. Undone.
5. Undone.
6. Done.



