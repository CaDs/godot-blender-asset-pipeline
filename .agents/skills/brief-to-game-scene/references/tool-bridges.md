# Interactive tool-bridge safety

Connected Blender and Godot tools accelerate inspection and iteration but do
not replace deterministic scripts or read-back.

For Blender: save before risky operations, keep source and processed collections
separate, inspect object/material counts after scripts, and verify the exported
GLB independently. Do not treat an MCP success message as export validation.

For Godot: choose one scene-edit channel per session. If a `.tscn` is edited on
disk while it is open, reload it and verify the scene path/tree before any live
mutation or save; otherwise a stale editor cache can overwrite the disk edit.
Read back the active scene before modifying it. Keep bridge GDScript small,
consistently tab-indented, free of nested functions, and returning a value on
every path. When diagnostics are opaque, bisect the snippet.

After any interactive mutation, write the persistent source, restart/import
from disk, and reproduce the capture through the command path. Evidence that
depends only on hidden editor state is not reproducible.
