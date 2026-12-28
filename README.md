# Newer Dance Editor
(v1.1.0)

----------------------------------------------------------------
Newer Dance Editor is a program which can edit and save copies of Dance.bin from Newer Super Mario Bros. Wii.

Newer's `CreditsBG.arc` cannot be opened by this tool (due to various issues surrounding the file), so you'll need to extract the `Dance.bin` file
manually in order to edit it. To do so, first decompress the file using a tool like [NSMBW Compress](https://horizon.miraheze.org/wiki/NSMBW_Compress),
then open the archive using BrawlBox or BrawlCrate. You will find the Dance.bin file at the the bottom of the file structure, and can export it from there.

Once you're done editing the file, simply save it, and replace the one in the archive with your edited copy.

Source code can be found at: 
https://github.com/MandyIGuess/Newer-Dance-Editor  

----------------------------------------------------------------

### Getting Started

If you don't care about having the bleeding-edge latest features, you can use the official builds. This is by far the easiest setup method. Just download a release, unzip it and run the executable.

If you want the very latest features, you'll need to run Newer Dance Editor from source.

### Running from Source

Download and install the following:
 * Python 3.12 (or newer) - http://www.python.org
 * PyQt 6.9 (or newer) - http://www.riverbankcomputing.co.uk/software/pyqt/intro

Run the following in a command prompt:  
`python newer_dance_editor.py`  

You can replace `python3` with the path to python.exe (including "python.exe" at the end) and `newer_dance_editor.py` with the path to newer_dance_editor.py (including "newer_dance_editor.py" at the end)


### Team
 * MandyIGuess - Developer

### Dependencies/Libraries/Resources

* Python 3 - Python Software Foundation (https://www.python.org)  
* Qt 6 - Nokia (http://qt.nokia.com)  
* PyQt5 - Riverbank Computing (http://www.riverbankcomputing.co.uk/software/pyqt/intro) 
* Interface Icons - Yusuke Kamiyamane 

### License

Newer Dance Editor is released under the GNU General Public License v3.
See LICENSE.txt in the distribution for information.

----------------------------------------------------------------

## Changelog

See CHANGELOG.md
