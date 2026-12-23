# MASTER PROMPT: BUILD AN ADVANCED RICKS CLIPS STORY GENERATOR SKILL

Act as a senior Blender developer, Python engineer, animation director, short-form video producer, and AI skill architect.

I have attached a ZIP file called **ricks-clips-kit.zip**. Your task is to study the entire project and use it as the foundation for building a significantly better, professional-grade AI skill.

Do not simply explain the ZIP or rewrite its README. I want you to build an actual working skill that can create high-quality animated storytelling videos from a simple idea or topic.

## 1. Study the original project

Carefully inspect every Python file and understand how the existing system works.

Pay particular attention to:

- Character generation using SVG and PNG.
- Character expressions, poses, and animations.
- Procedural 3D environment and world generation.
- Ships, buildings, objects, materials, lighting, and weather.
- Camera movements, framing, animation beats, and transitions.
- Story scenes and visual effects.
- Procedural sound effects.
- Narration timing and synchronized captions.
- Video rendering, color grading, audio mixing, and exporting.

Understand the relationship between the modules before modifying anything.

Preserve the useful features of the original project while improving its architecture and capabilities.

## 2. Build the actual skill

Create a complete, installable skill compatible with Claude Skills.

The skill should accept a simple instruction such as:

"Create a 40-second cinematic animated story about a captain who discovered a mysterious island."

It should automatically handle the production process instead of requiring me to manually configure every component.

The skill must include:

- A properly written SKILL.md.
- Organized Python scripts.
- Modular reusable components.
- Reference documentation.
- Installation and usage instructions.
- Troubleshooting documentation.
- Example projects.
- A clear folder structure.

Do not put the entire project into one massive Python file.

## 3. Improve the video generation system

### Character system

Build a reusable character generator supporting different character designs, clothing, facial expressions, poses, accessories, and animations.

Characters should maintain consistent appearances throughout the entire video.

Allow characters to interact naturally with objects and their environment.

### Environment system

Create detailed procedural environments with realistic depth and cinematic composition.

Support different environments such as:

- Historical towns and villages.
- Oceans, islands, and ships.
- Forests and mountains.
- Ancient civilizations.
- Cities and marketplaces.
- Fantasy environments.
- Storms, rain, fog, smoke, and fire effects.

Make environments reusable and customizable.

### Animation system

Improve character movement, object interactions, environmental animations, and physics-based effects.

Support smooth transitions, cinematic camera movements, dramatic reveals, tracking shots, close-ups, and action sequences.

Avoid stiff animations, repetitive camera angles, and scenes that look unfinished.

### Camera and cinematography

Make the camera behave like a professional filmmaker.

Use intentional framing, camera movement, composition, depth, and lighting.

Support both continuous one-take sequences with smooth transitions and traditional multi-shot storytelling.

Every scene should visually support the narration.

## 4. Advanced storytelling system

The skill must understand how to create engaging short-form stories.

Automatically generate:

1. A powerful opening hook within the first 1–3 seconds.
2. An interesting introduction.
3. A developing storyline.
4. Suspense, emotion, or curiosity.
5. Strong visual moments.
6. A satisfying ending.

Avoid unnecessary introductions, boring explanations, repetitive dialogue, and slow pacing.

Make the story suitable for TikTok, YouTube Shorts, and Instagram Reels.

Support Filipino, English, and other requested languages.

The narration must match the requested video duration.

## 5. Professional audio and captions

Improve the existing post-production system.

Include:

- Voice-over integration.
- Synchronized word-level captions.
- Cinematic background music.
- Procedural sound effects.
- Environmental ambience.
- Scene-specific audio effects.
- Smooth audio transitions.
- Automatic audio mixing and loudness control.

Captions should be readable, properly timed, visually appealing, and positioned safely within the video frame.

Allow the user to provide their own narration, music, and sound files.

Never pretend missing audio or assets exist. Provide sensible fallbacks and clearly report anything unavailable.

## 6. Rendering and exporting

Use Blender for 3D scene generation and animation, and FFmpeg for final video processing.

Default video settings:

- Resolution: 1080 × 1920.
- Aspect ratio: 9:16.
- Frame rate: 30 FPS.
- Format: MP4.
- Video codec: H.264.

Also support 16:9 and 1:1 when requested.

Add preview rendering, selected-frame previews, animation testing, and final rendering.

Optimize the process to avoid unnecessary rendering time and memory usage.

## 7. Make the system more reliable

This is extremely important.

The original project may depend on external assets, libraries, audio files, and hardcoded directories.

Identify missing assets and dependencies before attempting to run the project.

Improve the system by adding:

- Automatic dependency checks.
- Cross-platform file paths.
- Configurable project directories.
- Proper error handling.
- Detailed logging.
- Reproducible random seeds.
- Asset validation.
- Render recovery.
- Automatic output verification.
- Blender and FFmpeg compatibility checks.

Never claim that something works unless you have actually tested it.

Do not silently remove existing functionality just to make the project easier to build.

## 8. Creative improvements

Go beyond the original project.

Make the final videos feel more cinematic, polished, immersive, and engaging.

Improve lighting, material quality, environmental detail, animation smoothness, visual storytelling, sound design, and scene composition.

Introduce reusable templates for different storytelling genres.

The system should be flexible enough to produce historical stories, mysterious stories, educational videos, emotional stories, fictional adventures, and cinematic documentaries.

## 9. Final deliverables

I expect you to produce:

1. A complete working skill folder.
2. The SKILL.md file.
3. All required Python scripts.
4. Supporting documentation.
5. Example prompts.
6. A working example project.
7. A ZIP package containing the finished skill.

Test the scripts, verify the folder structure, check dependencies, and run a small end-to-end test wherever the environment permits.

Fix errors you discover rather than simply listing them.

If a feature cannot be completed or tested because assets or dependencies are missing, clearly explain the limitation and provide the best working fallback.

**MOST IMPORTANT:** Use the attached ricks-clips-kit.zip as your technical foundation. Preserve its modular procedural animation approach and improve it into a complete, reusable AI animated storytelling production skill.

I want a real working production system, not just a collection of ideas, documentation, or pseudocode.
