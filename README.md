# CrochetApp

**Author:** Kacper Potaczała

## Basic Info

This project was created to help with crocheting using grid patterns.

It is a private project created for use by my friends and family.

## Table of Contents

- [How this project helps](#how-this-project-helps)
- [Releases](#releases)
- [Installation](#installation)
- [How to use the app](#how-to-use-the-app)
- [Important information regarding the app](#important-information-regarding-the-app)
- [Known Bugs](#known-bugs)
- [Notes](#notes)

---

## How this project helps

The main difficulty when crocheting with grid patterns is remembering which row you are currently on.

This is why the app highlights the current row, and you can switch it using a button or key press. If you need to return to a previous row, you can also do that.

The app also has a stitch counter as well as a direction display that changes automatically or manually when switching rows.

It also saves your progress (current row, stitch counter, direction of crocheting). If you leave the app, it saves everything automatically.

It also helps with calculating how many rows and columns a project has. For now, it works on square selection, but it will be improved in the future. For more info, check [Notes](#notes).

Last but not least, all projects are sorted by modification time, which ensures that recent projects are at the top and older ones at the bottom of the load list.

---

## Releases

All releases can be found [here](https://github.com/QG1414/CrochetApp/releases).

Old releases < 1.1.0 are highly unoptimized, so it is strongly recommended to use the newest releases that are tested and optimized.

New releases are planned to be made using a different GUI framework with a finalized graphical design.

---

## Installation

To install the app, go to the releases page [here](https://github.com/QG1414/CrochetApp/releases) and select the release that you would like to use.

On the releases page, download the installer named: `CrochetAppInstaller.exe`.

After this, launch the installer, select your preferred app location, and finish the installation.

You can then start using the app by running: `CrochetApp`.

---

## How to use the app

### First use

Launch the app: `CrochetApp`.

Start by naming your first project. When naming it, please follow naming conventions recommended by [Microsoft](https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file), as this ensures that the save folder will be created correctly.

After this, click outside the text input or press Enter. The "Import Image" button should become active—press it.

In the new window, press the "Load Image" button. This will open a selection window—simply select the image you want to import and press "Open".

You can zoom the image using the "Zoom Image" button or go straight to selecting one square of the grid pattern.

To select the square that will be used to calculate rows and columns, press the "Start Selecting Square" button and drag the cursor over the image so that the green square covers exactly one cell.

This should display numbers at the top (columns) and on the left side (rows). You can manually correct any errors by pressing the buttons on the right side with the number of rows/columns—they will automatically update the values in the view.

When all numbers cover every cell in the first row and first column, the setup is complete. You can then press "Save Data".

After pressing it, the crocheting screen will be displayed.

In the center, you will see your original image with the number of columns above and rows on the left side.

The current row is highlighted to indicate where you are while working on a project.

To switch to the next row, press the up/down arrow keys or use the buttons at the bottom of the app labeled "Back" and "Next".

On the right side, you will see an arrow pointing either `<--` or `-->`. This indicates the direction of crocheting. If you prefer to start from left to right, press the "Change Direction" button to switch it manually.

While switching rows, this arrow will automatically change direction.

At the bottom of the screen, there is a stitch counter, which works by manually pressing the buttons.

If you finish your project for the day, you can simply close the app—the progress will be saved automatically. Alternatively, press the "X" located on the left side of the app (in older versions, there was an "Exit" label instead). This will return you to the main menu.

---

### Loading the project

When you return to the app, your project will be saved and can be accessed from the main menu.

On the right side of the main menu, there is a list of all your projects. To run one, simply press the "Load Project" button.

If you have finished a project and do not want to store it anymore, press the "Delete Project" button twice. The first press asks for confirmation.

---

### Creating a new project while having saves

It is important to know that when creating a new project, its name cannot be the same as any existing project.

The app will not allow duplicate names and will block the "Import Image" button until the name is changed to something unique.

---

## Important information regarding the app

There are some important things users should know while using the app:

1. Names containing spaces will be automatically changed to "_" (e.g., "My Project" -> "My_Project")
2. You can only import images with the following extensions: ".jpg", ".png", ".web", ".jfif"
3. All images are additionally stored in the save folder, so you can safely delete the source file
4. While crocheting, the app will use additional space equal to the loaded image size due to temporary file creation

---

## Known Bugs

- Slow first launch
- Small labels in larger projects (30+ rows/columns)
- No option to edit saved projects
- Zoom works only with preset values and always zooms toward the top-left corner

---

## Notes

- The project is still under development
- Future improvements and stabilization are planned  
- The project will be rewritten from Kivy to PyQt6 due to limitations of the current framework
- Row and column calculation will be automated using machine learning methods
