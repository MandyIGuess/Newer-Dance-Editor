#!/usr/bin/python
# -*- coding: latin-1 -*-

# Newer Dance Editor - Edits NewerSMBW's Dance.bin
# Version 1.1.0
# Copyright (C) 2026 MandyIGuess

# This file is part of Newer Dance Editor.

# Newer Dance Editor is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

# Newer Dance Editor is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.

# You should have received a copy of the GNU General Public License
# along with Newer Dance Editor.  If not, see <http://www.gnu.org/licenses/>.


# newer_dance_editor.py
# This is the main executable for Newer Dance Editor


################################################################
################################################################

APP_VERSION: str = 'v1.1.0'

import os
import struct
import sys

from PyQt6 import QtCore, QtGui, QtWidgets

################################################################
################################################################
################################################################
#################### File data Classes #########################


class DataEntry():
    """
    Class that represents dance data info
    """

    def __init__(self, frame: int = 0, tempo: int = 120, dance_obj_val: int = 0, bahp_val: int = 0, accent: int = 0) -> None:
        self.frame = frame
        self.tempo = tempo
        self.dance_obj_val = dance_obj_val
        self.bahp_val = bahp_val
        self.accent = accent


class DanceBin():
    """
    Class that represents a Dance.bin file
    """

    def __init__(self, data: bytes | None = None) -> None:
        self.entries: list[DataEntry] = []

        try:
            self.load_binary(data)
        except:
            self.entries: list[DataEntry] = []

    def load_binary(self, data: bytes | None) -> None:
        """
        Loads a Dance.bin file
        """
        if data is None:
            return
        
        # There's no header so we just go until we have nothing left
        entries: list[DataEntry] = []
        entry_struct = struct.Struct('>IBBBB')

        # Ignores the last 8 bytes, the end-of-file is represented with a dummy entry
        for offset in range(0, len(data) - 8, 8):
            entry = entry_struct.unpack_from(data, offset)
            entries.append(DataEntry(*entry))

        self.entries = entries

    def save_binary(self) -> bytes:
        """
        Returns data that can be saved to a file
        """
        offset = 0
        entry_struct = struct.Struct('>IBBBB')
        buffer = bytearray((len(self.entries) * 8) + 8)

        for entry in self.entries:
            entry_struct.pack_into(buffer, offset, entry.frame, entry.tempo, entry.dance_obj_val, entry.bahp_val, entry.accent)
            offset += 8

        # Add dummy entry
        for i in range(8):
            buffer[offset + i] = 0x00

        return bytes(buffer)


################################################################
################################################################
################################################################
######################### UI Classes ###########################

def get_icon(name: str) -> QtGui.QIcon:
    """
    Gets an icon from the icon directory
    """
    path = os.path.join('resources', 'icon', name)
    return QtGui.QIcon(path)


class DragDropPicker(QtWidgets.QListWidget):
    """
    A list widget which calls a function when an item's been moved
    """
    def __init__(self, handler) -> None:
        super().__init__()
        self.handler = handler
        self.setDragDropMode(QtWidgets.QListWidget.DragDropMode.InternalMove)

    def dropEvent(self, event: QtGui.QDropEvent | None) -> None:
        super().dropEvent(event)
        self.handler()


class DanceViewer(QtWidgets.QWidget):
    """
    Widget that allows you to view the data in Dance.bin
    """

    def __init__(self) -> None:
        super().__init__()
        self.file: DanceBin | None = None

        picker_box = QtWidgets.QGroupBox('Entries')
        self.picker = DragDropPicker(self.handle_drag_drop)
        self.add_button = QtWidgets.QPushButton('Add')
        self.remove_button = QtWidgets.QPushButton('Remove')

        # Add some tooltips
        self.add_button.setToolTip('<b>Add:</b><br>Adds an entry to the end of the file')
        self.remove_button.setToolTip('<b>Remove:</b><br>Removes the currently selected entry')

        # Connect them to handlers
        self.picker.currentItemChanged.connect(self.select_message)
        self.add_button.clicked.connect(self.handle_add)
        self.remove_button.clicked.connect(self.handle_remove)

        # Disable them for now
        self.picker.setEnabled(False)
        self.add_button.setEnabled(False)
        self.remove_button.setEnabled(False)

        # Setup the entry list
        box_lyt = QtWidgets.QGridLayout()
        box_lyt.addWidget(self.picker, 0, 0, 1, 2)
        box_lyt.addWidget(self.add_button, 1, 0)
        box_lyt.addWidget(self.remove_button, 1, 1)
        picker_box.setLayout(box_lyt)

        # Create the entry editor
        self.entry_box = QtWidgets.QGroupBox('Entry')
        self.edit = EntryEditor()
        self.edit.data_changed.connect(self.update_list)

        edit_lyt = QtWidgets.QVBoxLayout()
        edit_lyt.addLayout(self.edit)
        self.entry_box.setLayout(edit_lyt)

        main_layout = QtWidgets.QHBoxLayout()
        main_layout.addWidget(picker_box)
        main_layout.addWidget(self.entry_box)
        self.setLayout(main_layout)

    def set_file(self, file: DanceBin) -> None:
        """
        Changes the file to view
        """
        self.file = file
        self.picker.clear()
        self.edit.clear()
        self.entry_box.setTitle('Entry Editor')

        # Enable widgets
        self.picker.setEnabled(True)
        self.add_button.setEnabled(True)
        self.remove_button.setEnabled(True)

        # Add entries
        for entry in file.entries:
            item = QtWidgets.QListWidgetItem(f'Entry at Frame {entry.frame}')
            item.setData(QtCore.Qt.ItemDataRole.UserRole, entry)
            self.picker.addItem(item)

        self.remove_button.setEnabled(len(file.entries) > 0)

    def save_file(self) -> bytes:
        """
        Returns the file in saved form
        """
        if self.file is None:
            return bytes(0x00)

        return self.file.save_binary() # self.file does this for us

    def select_message(self) -> None:
        """
        Handles the user picking a message
        """
        self.edit.clear()

        # Get the current item (it's None if nothing's selected)
        currentItem = self.picker.currentItem()

        # Enable/disable the Remove button
        self.remove_button.setEnabled(currentItem != None)

        # Get the entry
        if currentItem == None:
            return

        entry = currentItem.data(QtCore.Qt.ItemDataRole.UserRole)

        # Set up the editor
        self.edit.set_entry(entry)

    def update_list(self) -> None:
        """
        Updates the item names in the list
        """
        for i in range(self.picker.count()):
            item = self.picker.item(i)
            if item is None:
                return

            entry: DataEntry = item.data(QtCore.Qt.ItemDataRole.UserRole)
            item.setText(f'Entry at Frame {entry.frame}')

    def handle_drag_drop(self) -> None:
        """
        Handles dragging and dropping
        """
        # First, update the file
        new_entries: list[DataEntry] = []
        for item in self.picker.findItems('', QtCore.Qt.MatchFlag.MatchContains):
            entry = item.data(QtCore.Qt.ItemDataRole.UserRole)
            new_entries.append(entry)

        if self.file is not None:
            self.file.entries = new_entries

    def handle_add(self) -> None:
        """
        Handles the user clicking Add
        """
        entry = DataEntry()
        if self.file is not None:
            self.file.entries.append(entry)

        item = QtWidgets.QListWidgetItem(f'Entry at Frame {entry.frame}')
        item.setData(QtCore.Qt.ItemDataRole.UserRole, entry)
        self.picker.addItem(item)

    def handle_remove(self) -> None:
        """
        Handles the user clicking Remove
        """
        item = self.picker.currentItem()
        if item is None:
            return

        entry = item.data(QtCore.Qt.ItemDataRole.UserRole)

        # Remove it from file and the picker
        if self.file is not None:
            self.file.entries.remove(entry)
        self.picker.takeItem(self.picker.row(item))

        # Clear the selection
        self.edit.clear()
        self.picker.clearSelection()
        self.remove_button.setEnabled(False)


class EntryEditor(QtWidgets.QFormLayout):
    """
    Widget that allows you to edit the data in an entry
    """
    data_changed = QtCore.pyqtSignal()

    bahp_data: dict[int, str] = {
        0: 'None',
        2: 'Face Right',
        4: 'Face Left',
        8: 'Crouch',
        0x10: 'Small Jump',
        0x20: 'Large Jump',
        0x40: 'Spin Jump',
        0x80: 'Face Screen Center',
    }

    def __init__(self) -> None:
        super().__init__()
        self.entry: DataEntry | None = None

        # Create widgets
        self.frame = QtWidgets.QSpinBox()
        self.frame.setRange(0, 0x7FFFFFFF)
        self.frame.setToolTip('<b>Frame:</b><br>This determines which frame the data will be applied on.')
        self.frame.valueChanged.connect(self.set_frame)

        self.tempo = QtWidgets.QSpinBox()
        self.tempo.setRange(0, 255)
        self.tempo.setToolTip('<b>Tempo:</b><br>This determines the tempo of the background music.')
        self.tempo.valueChanged.connect(self.set_tempo)

        self.dance_val = QtWidgets.QSpinBox()
        self.dance_val.setRange(0, 255)
        self.dance_val.setToolTip('<b>Dancing Coin/Block Value:</b><br>This value influences the movement of Dancing Coins/Blocks.')
        self.dance_val.valueChanged.connect(self.set_dance_val)

        self.bahp_action = QtWidgets.QComboBox()
        self.bahp_action.setToolTip('<b>Player Action:</b><br>This determines how players will react to the music.')
        self.bahp_action.currentIndexChanged.connect(self.set_bahp_action)

        for bit, text in self.bahp_data.items():
            self.bahp_action.addItem(text, bit)

        self.unused = QtWidgets.QSpinBox()
        self.unused.setRange(0, 255)
        self.unused.setToolTip('<b>Unused 0x08:</b><br>This controls the progression of the retail credits sequence. Newer does not make use of this value.')
        self.unused.valueChanged.connect(self.set_unused)

        # Set up a layout
        self.addRow('Frame:', self.frame)
        self.addRow('Tempo:', self.tempo)
        self.addRow('Dancing Coin/Block Value:', self.dance_val)
        self.addRow('Player Action:', self.bahp_action)
        self.addRow('Unused 0x08:', self.unused)

        # Clear everything
        self.clear()

    def clear(self) -> None:
        """
        Clears all data from the editor
        """
        self.entry = None

        self.frame.setEnabled(False)
        self.frame.setValue(0)

        self.tempo.setEnabled(False)
        self.tempo.setValue(120)

        self.dance_val.setEnabled(False)
        self.dance_val.setValue(0)

        self.bahp_action.setEnabled(False)
        self.bahp_action.setCurrentIndex(0)

        self.unused.setEnabled(False)
        self.unused.setValue(0)

    def set_entry(self, entry: DataEntry) -> None:
        """
        Sets the current data entry
        """
        self.entry = entry

        self.frame.setEnabled(True)
        self.frame.setValue(entry.frame)

        self.tempo.setEnabled(True)
        self.tempo.setValue(entry.tempo)

        self.dance_val.setEnabled(True)
        self.dance_val.setValue(entry.dance_obj_val)

        self.bahp_action.setEnabled(True)
        index = self.bahp_action.findData(entry.bahp_val)
        self.bahp_action.setCurrentIndex(0 if index == -1 else index)

        self.unused.setEnabled(True)
        self.unused.setValue(entry.accent)

    def set_frame(self) -> None:
        """
        Handles changes to the frame
        """
        if self.entry is None:
            return

        self.entry.frame = self.frame.value()
        self.data_changed.emit()

    def set_tempo(self) -> None:
        """
        Handles changes to the tempo
        """
        if self.entry is None:
            return

        self.entry.tempo = self.tempo.value()
        self.data_changed.emit()

    def set_dance_val(self) -> None:
        """
        Handles changes to the dance value
        """
        if self.entry is None:
            return

        self.entry.dance_obj_val = self.dance_val.value()
        self.data_changed.emit()

    def set_bahp_action(self) -> None:
        """
        Handles changes to the bahp action
        """
        if self.entry is None:
            return

        self.entry.bahp_val = self.bahp_action.currentData()
        self.data_changed.emit()

    def set_unused(self) -> None:
        """
        Handles changes to the unused field
        """
        if self.entry is None:
            return

        self.entry.accent = self.unused.value()
        self.data_changed.emit()


class CheckDuplicateEntriesDlg(QtWidgets.QDialog):
    """
    Dialog which checks for duplicate entries (ones that occur at the same frame)
    """
    def __init__(self, file: DanceBin) -> None:
        super().__init__()
        self.setWindowTitle('Conflicts')
        self.setWindowIcon(get_icon('magnifier--exclamation'))

        frames: list[list[int]] = []

        # Find duplicates
        for entry in file.entries:
            val = entry.frame

            counter: list[int] = []
            found = False
            for acounter in frames:
                if acounter[0] == val:
                    counter = acounter
                    found = True

            if found == True:
                counter[1] += 1
            else:
                counter = [val, 1]
                frames.append(counter)

        # Sort it
        frames = sorted(frames, key=lambda entry: entry[0])

        # Make a header label
        head = QtWidgets.QLabel('The file has been scanned. Problems are listed below:')

        # Make a list widget
        conflict_list = QtWidgets.QListWidget()
        conflict_list.setSelectionMode(conflict_list.SelectionMode.NoSelection)

        for id in frames:
            if id[1] > 1:
                conflict_list.addItem(f'There are {id[1]} messages with a frame ID of {id[0]}.')

        # Make the buttonbox
        button_box = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.StandardButton.Close)
        button_box.rejected.connect(self.accept)

        # Make a layout
        main_layout = QtWidgets.QVBoxLayout()
        main_layout.addWidget(head)
        main_layout.addWidget(conflict_list)
        main_layout.addWidget(button_box)
        self.setLayout(main_layout)


################################################################
################################################################
################################################################
######################### Main Window ##########################

class MainWindow(QtWidgets.QMainWindow):
    """
    Main window
    """

    def __init__(self) -> None:
        super().__init__()
        self.path = ''
        self.name = ''

        # Create the viewer
        self.view = DanceViewer()
        self.setCentralWidget(self.view)

        # Create the menubar and a few actions
        self.setup_menus()
        self.show()

        # Automatically make a new file
        self.new_file()

    def set_title(self) -> None:
        """
        Sets the window title
        """
        self.setWindowTitle(self.name)

    def create_action(self, menu: QtWidgets.QMenu, text: str, shortcut: str, icon: str, slot, enabled: bool = True) -> QtGui.QAction:
        """
        Handles creating an action
        """
        act = menu.addAction(get_icon(icon), text)
        if act is None:
            return QtGui.QAction()

        act.setShortcut(shortcut)
        act.triggered.connect(slot)
        act.setEnabled(enabled)
        return act

    def setup_menus(self) -> None:
        """
        Sets up the menubar
        """
        menu_bar = self.menuBar()
        if menu_bar is None:
            return

        # File Menu
        file_menu = menu_bar.addMenu('&File')
        if file_menu is None:
            return

        new_act = self.create_action(file_menu, 'New File', 'Ctrl+N', 'document', self.new_file)
        open_act = self.create_action(file_menu, 'Open File...', 'Ctrl+O', 'folder-open', self.open_file)
        self.save_act = self.create_action(file_menu, 'Save File', 'Ctrl+S', 'disk-black', self.save_file, False)
        self.save_as_act = self.create_action(file_menu, 'Save File As...', 'Ctrl+Shift+S', 'disk-black-plus', self.save_as, False)
        file_menu.addSeparator()
        self.check_act = self.create_action(file_menu, 'Check for Duplicate Entries...', 'Ctrl+I', 'magnifier--exclamation', self.check_entries, False)
        file_menu.addSeparator()
        exit_act = self.create_action(file_menu, 'Exit', 'Ctrl+Q', 'cross-circle-frame', self.close)

        # Help Menu
        help_menu = menu_bar.addMenu('&Help')
        if help_menu is None:
            return

        about_act = self.create_action(help_menu, 'About...', 'Ctrl+H', 'information-frame', self.about)
        changelog_act = self.create_action(help_menu, 'Changelog...', 'Ctrl+Alt+C', 'blue-document-list', self.changelog)

    def new_file(self) -> None:
        """
        Handles creating a new file
        """
        file = DanceBin()
        self.view.set_file(file)

        self.path = ''
        self.name = 'Untitled'
        self.set_title()

        self.save_act.setEnabled(True)
        self.save_as_act.setEnabled(True)
        self.check_act.setEnabled(True)

    def open_file(self) -> None:
        """
        Handles file opening
        """
        path = QtWidgets.QFileDialog.getOpenFileName(self, 'Open File', '', 'Binary Files (*.bin);;All Files (*)')[0]
        if path == '':
            return

        self.path = path

        # Open the file
        try:
            file = open(path, 'rb')
        except:
            return

        data = file.read()
        file.close()

        self.name = os.path.basename(path)
        self.set_title()

        # Update the viewer with this data
        self.view.set_file(DanceBin(data))

        # Enable saving
        self.save_act.setEnabled(True)
        self.save_as_act.setEnabled(True)
        self.check_act.setEnabled(True)

    def get_save_path(self) -> bool:
        """
        Handles getting the file path
        """
        path = QtWidgets.QFileDialog.getSaveFileName(self, 'Save File', '', 'Binary Files (*.bin);;All Files (*)')[0]
        if path == '':
            return False

        self.path = path
        return True

    def save_file(self) -> None:
        """
        Handles file saving
        """
        if self.path == '':
            if not self.get_save_path():
                return

            self.name = os.path.basename(self.path)
            self.set_title()

        data = self.view.save_file()

        # Save to the file
        file = open(self.path, 'wb')
        file.write(data)
        file.close()

    def save_as(self) -> None:
        """
        Handles saving to a new file
        """
        if not self.get_save_path():
            return

        # Save it
        self.save_file()

        self.name = os.path.basename(self.path)
        self.set_title()

        # Enable saving
        self.save_act.setEnabled(True)

    def check_entries(self) -> None:
        """
        Handles checking for duplicate entries
        """
        file = self.view.file
        if file is not None:
            CheckDuplicateEntriesDlg(file).exec()

    def about(self) -> None:
        """
        Shows the About dialog
        """
        try:
            readme = open('README.md', 'r').read()
        except:
            readme = f'Newer Dance Editor {APP_VERSION} by MandyIGuess\n(No README.md found!)\nLicensed under GPLv3'

        text = QtWidgets.QTextBrowser()
        text.setMarkdown(readme)
        text.setReadOnly(True)

        dlg = QtWidgets.QDialog()
        dlg.setWindowTitle('About')
        dlg.setWindowIcon(get_icon('information-frame'))

        button_box = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.StandardButton.Close)
        button_box.accepted.connect(dlg.accept)
        button_box.rejected.connect(dlg.accept)

        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(text)
        layout.addWidget(button_box)

        dlg.setLayout(layout)
        dlg.setMinimumWidth(384)
        dlg.exec()

    def changelog(self) -> None:
        """
        Shows the changelog file
        """
        try:
            readme = open('CHANGELOG.md', 'r').read()
        except:
            readme = f'No CHANGELOG.md found!'

        text = QtWidgets.QTextBrowser()
        text.setMarkdown(readme)
        text.setReadOnly(True)

        dlg = QtWidgets.QDialog()
        dlg.setWindowTitle('Changelog')
        dlg.setWindowIcon(get_icon('blue-document-list'))

        button_box = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.StandardButton.Close)
        button_box.accepted.connect(dlg.accept)
        button_box.rejected.connect(dlg.accept)

        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(text)
        layout.addWidget(button_box)

        dlg.setLayout(layout)
        dlg.setMinimumWidth(550)
        dlg.exec()


################################################################
################################################################
################################################################
############################ Main() ############################

def main():
    """
    Main startup function
    """
    app = QtWidgets.QApplication(sys.argv)
    app.setApplicationDisplayName(f'Newer Dance Editor {APP_VERSION}')
    app.setWindowIcon(get_icon('music-beam'))

    _ = MainWindow()
    sys.exit(app.exec())

if __name__ == '__main__': main()
