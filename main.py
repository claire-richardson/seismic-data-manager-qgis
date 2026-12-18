import os
import csv

from qgis.core import (QgsCoordinateReferenceSystem,
                       QgsCoordinateTransform,
                       QgsFeature,
                       QgsField,
                       QgsGeometry,
                       QgsCsException,
                       QgsPointXY,
                       QgsProject,
                       QgsVectorLayer,
                       QgsWkbTypes)
from qgis.PyQt.QtGui import QAction, QIcon, QFont
from qgis.PyQt.QtCore import Qt, QMetaType
from qgis.PyQt.QtWidgets import (QMainWindow,
                                 QPushButton,
                                 QLabel,
                                 QFrame,
                                 QFileDialog,
                                 QWidget,
                                 QVBoxLayout,
                                 QHBoxLayout,
                                 QLineEdit,
                                 QTextEdit,
                                 QTableWidget,
                                 QScrollArea,
                                 QTableWidgetItem,
                                 QComboBox,
                                 QCheckBox,
                                 QMessageBox,
                                 QDialog,
                                 QDialogButtonBox
                                )

plugin_dir = os.path.dirname(__file__)

# Define the plugin's main window
class SeismicManagerDialog(QMainWindow):
    
    # Define the constructor.
    ## Call the parent QMainWindow class, set its initial attributes.
    def __init__(self, parent=None, iface=None):
        super().__init__(parent)
        self.iface = iface
        self.setWindowTitle(window_name)
        self.initGui()

    # Define the UI initializer
    ## Add widgets here and define their initial attributes
    def initGui(self):
        #############
        # ADD WIDGETS
        #############
        self.window_title = QLabel("Seismic positioning data manager")
        self.window_title.setStyleSheet("font-weight: bold; font-size: 22px;")
        self.window_title_label = QLabel(
            "This plugin offers an interface and functionality to import, parse, and export seismic positioning data according to specifications from the Society of Exploration Geophysicists (SEG).<br><br>" \
            "Currently supported input formats include:<br>" \
            "- SEG P1 (.sp1)<br>" \
            "- SPS (.sps, .rps)<br>" \
            "- CSV (.csv)<br><br>" \
            "- TXT (.txt)<br><br>" \
            "Currently supported output formats include:<br>" \
            "- SEG P1 (.sp1)<br>" \
            "- SPS (.sps, .rps)<br><br>" \
            "Find SEG specification information here: <a href=\"https://seg.org/publications/seg-technical-standards/\">SEG Technical Standards</a>"
        )
        self.window_title_label.setTextFormat(Qt.TextFormat.RichText)
        self.window_title_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        self.window_title_label.setOpenExternalLinks(True)
        self.window_title_label.setWordWrap(True)
        self.window_title_label.setStyleSheet("font-size: 14px;")
        
        # Input file selector
        ## Widget: Label for input file selector
        self.input_file_label = QLabel("Select input file:")
        self.input_file_label.setStyleSheet("font-weight: bold; font-size: 16px;")
        self.refresh_button = QPushButton("Refresh", self)
        ## Widget: label for import type selection
        self.import_type_label = QLabel("Select import type:")
        self.import_type_label.setStyleSheet("font-size: 14px;")
        ## Widget: combo box for import type selection
        self.import_type_dropdown = QComboBox()
        self.import_type_dropdown.addItems(["File upload", "Map layer"])
        #
        # map layer option widgets
        ## Widget: dropdown for selecting a point layer
        self.map_layer_import_name_label = QLabel("Select a map layer:")
        self.map_layer_import_name_dropdown = QComboBox(self)
        self.update_map_layer_dropdown()
        self.map_layer_type_dropdown = QComboBox(self)
        self.map_layer_type_label = QLabel("SEG file type:")
        self.map_layer_type_dropdown.addItems(list(seg_header_specs))
        self.map_layer_crs_label = QLabel("Output coordinates CRS:")
        self.map_layer_crs_dropdown = QComboBox(self)
        self.map_layer_crs_options = {
            "WGS 84 (EPSG:4326)": "EPSG:4326",
            "NAD83 (EPSG:4269)": "EPSG:4269",
            "NAD27 (EPSG:4267)": "EPSG:4267",
            "WGS 84 / Pseudo-Mercator (EPSG:3857)": "EPSG:3857",
        }
        for zone in range(1, 61):
            self.map_layer_crs_options[
                f"WGS 84 / UTM zone {zone}N (EPSG:326{zone:02d})"
            ] = f"EPSG:326{zone:02d}"
            self.map_layer_crs_options[
                f"WGS 84 / UTM zone {zone}S (EPSG:327{zone:02d})"
            ] = f"EPSG:327{zone:02d}"
        self.update_map_layer_crs_options()
        self.map_layer_fields_heading = QLabel("SEG headers to save\n (Lat/Lon automatically extracted):")
        self.map_layer_fields_heading.setStyleSheet("font-style: underline;")
        self.map_layer_attributes_heading = QLabel("Possible corresponding headers\nfrom layer metadata:")
        self.map_layer_attributes_heading.setStyleSheet("font-style: underline;")
        self.map_layer_load_button = QPushButton("Load layer", self)
        # 
        # file upload option widgets
        ## Widgets: Label, line edit box, and push button
        self.input_file_selector_label = QLabel("Choose a file:")
        self.input_file_selector_line = QLineEdit(self)
        self.input_file_selector_button = QPushButton("Browse", self)
        ## Widgets: Header content definition
        self.header_content_definition_title = QLabel("Provide file header content information:")
        self.header_content_definition_type_label = QLabel("File header content indicator type:")
        self.header_content_definition_type_dropdown = QComboBox()
        self.header_content_definition_type_dropdown.addItems(["Symbol/Letter", "Lines to skip"])
        self.header_content_definition_value_label = QLabel("File header content indicator (symbol, letter, or lines to skip):")
        self.header_content_definition_value_line = QLineEdit(self)
        self.header_content_definition_value_line.setMaximumWidth(50)
        self.header_content_definition_load_button = QPushButton("Load file", self)

        # Output file selector
        ## Widget: Label for output file selector
        self.output_label = QLabel("Output file: ")
        self.output_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        ## Widget: Push button to enter export file name
        self.output_button = QPushButton("Save File", self)
        ## Widget: Line edit box to display input file name
        self.output_line = QLineEdit(self)
        ## Widget: Checkbox for CSV saving
        self.csv_save_checkbox = QCheckBox(text = "Save table as CSV?")
        
        # Header display
        ## Widget: Labels for the header material box
        self.header_label = QLabel("File header content:")
        self.header_label.setStyleSheet("font-weight: bold; font-size: 16px;")
        self.header_doc_label = QLabel(
            "Use the text box below to review and edit file header content if necessary. "
            "Any changes made here will be retained in the final output file. "
            "Note that SEG specifications require exactly 20 lines of header content per "
            "header block, each starting with 'H', that includes "
            "<a href=\"mandatory-information\">some mandatory information</a>. "
            "It is recommended to add your own 20-line header block and content if it is "
            "not already included in the input file (e.g., if you're importing from a "
            "CSV or a map layer)."
        )
        self.header_doc_label.setTextFormat(Qt.TextFormat.RichText)
        self.header_doc_label.setStyleSheet("font-size: 14px;")
        self.header_doc_label.setWordWrap(True)
        self.header_doc_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        self.header_doc_label.linkActivated.connect(self.show_mandatory_information_dialog)
        self.header_template_button = QPushButton("Add SEG header block template", self)
        ## Widget: Text box to display the header material
        self.header_text = QTextEdit(self)
        self.header_text.setFont(QFont('Courier'))
        
        # Data preview display
        ## Widget: Labels for the columnized data box
        self.data_columnized_title = QLabel("Data viewer:")
        self.data_columnized_title.setStyleSheet("font-weight: bold; font-size: 16px;")
        self.data_columnized_label = QLabel("The text box below shows the raw data in the input file for reference.")
        self.data_columnized_label.setStyleSheet("font-size: 14px;")
        self.data_columnized_label.setWordWrap(True)
        ## Widget: Text box to display the data preview
        self.data_columnized_text = QTextEdit(self)
        self.data_columnized_text.setFont(QFont('Courier'))
        
        # Data parser table
        ## Widget: Label for the data parser section
        self.data_parser_title = QLabel("Data parser:")
        self.data_parser_title.setStyleSheet("font-weight: bold; font-size: 16px;")
        self.data_parser_label = QLabel("Use this table and the controls below to parse the input file into the data headers listed in the desired SEG file type specification. Use the Auto-parse section to select the specification and automatically assign data headers and columns. If there is an implicit decimal in the Latitude and Longitude fields, indicate the number of decimal places there are in the provided box. If an automatically assigned column populats incorrectly in the attribute table, remove it using the `Remove column` button and assign it manually using the Manual parse controls.\n\n" \
        "Use the Manual parse controls to manually assign a data header and corresponding data:\n" \
        "-  For a given data header, identify the column numbers where the values start and end. You can do this by simply highlighting the relevant columns and clicking 'Add header and data', or by manually entering the values.\n"
        "-  If the values for a given data header include an implicit decimal point, provide the column number of the ones place (i.e., the value that should appear directly to the left of the decimal point).\n\n" \
        "The data headers in the dropdown box are possible headers from all supported SEG specifications. Besides the primary file header content, which is handled in the top left box above, only the data passed through the parser and populated in the attribute table is retained and used to make the final outputs. Thus, anything unassigned (e.g., whitespace) will be ignored.\n\n"
        "Note that the order of the data headers in the attribute table does not need to correspond to the order in the specification.\n")
        self.data_parser_label.setWordWrap(True)
        self.data_parser_label.setStyleSheet("font-size: 14px;")
        ## Widget: Table for parsing input
        self.data_parser_table = QTableWidget()
        self.data_parser_table.setMaximumHeight(180)

        # data parser controls:
        # Auto-parse controls
        ## Widget: Dropdown for SEG Specs
        ## Widget: Label for the auto parser
        self.auto_parser_title = QLabel("Auto-parse:")
        self.auto_parser_title.setStyleSheet("font-size: 14px; text-decoration: underline;")
        self.seg_spec_dropdown_label = QLabel("SEG file type:")
        self.seg_spec_dropdown_label.setStyleSheet("font-size: 14px;")
        self.seg_spec_dropdown = QComboBox()
        self.seg_spec_dropdown.addItems(list(seg_header_specs))
        ## Widget: Push buttons for autoparse
        self.autoparse_button = QPushButton("Auto-parse", self)
        ## Widget: label for decimal places in lat/lon fields
        # self.lat_lon_decimal_title = QLabel("")
        # self.lat_lon_decimal_title.setStyleSheet("font-size: 14px;")
        self.lat_lon_decimal_label = QLabel("Decimal places in lat/lon values:")
        self.lat_lon_decimal_label.setStyleSheet("font-size: 14px;")
        self.lat_lon_decimal_box = QLineEdit(self)

        #
        # Manual parse controls
        ## Widget: Label for the manual parser
        self.manual_parser_title = QLabel("Manual parse:")
        self.manual_parser_title.setStyleSheet("font-size: 14px; text-decoration: underline;")
        ## Widget: Header dropdown:
        self.data_parser_headers_label = QLabel("Header:")
        self.data_parser_headers_label.setStyleSheet("font-size: 14px;")
        self.data_parser_headers = QComboBox()
        self.data_parser_headers.addItems(possible_headers)
        ## Widget: Start column text box
        self.data_parser_headers_start_label = QLabel("Start column #:")
        self.data_parser_headers_start_label.setStyleSheet("font-size: 14px;")
        self.data_parser_headers_start_box = QLineEdit(self)
        ## Widget: End column text box
        self.data_parser_headers_end_label = QLabel("End column #:")
        self.data_parser_headers_end_label.setStyleSheet("font-size: 14px;")
        self.data_parser_headers_end_box = QLineEdit(self)
        ## Widget: Decimal column text box
        self.data_parser_headers_decimal_label = QLabel("Decimal column # (ones place):")
        self.data_parser_headers_decimal_label.setStyleSheet("font-size: 14px;")
        self.data_parser_headers_decimal_box = QLineEdit(self)
        ## Widget: Push button to parse and regenerate parse preview
        self.data_parser_button = QPushButton("Add header and data", self)
        #
        # Remove column controls
        ## Widget: button to remove a column if needed:
        self.remove_column_button = QPushButton("Remove column", self)

        # Data attribute table
        ## Widget: Table to show the parsed data
        self.data_attribute_table_title = QLabel("Attribute table:")
        self.data_attribute_table_title.setStyleSheet("font-weight: bold; font-size: 16px;")
        self.data_attribute_table_label = QLabel("Use the attribute table below to make sure that everything is processed correctly. If you make a mistake (e.g., assign the wrong header name), you can click on the header to highlight a column and then use the 'Remove column' button to erase it from the table and restart.")
        self.data_attribute_table_label.setStyleSheet("font-size: 14px;")
        self.data_attribute_table = QTableWidget()
        ## Widget: Button for plotting
        self.plotting_button = QPushButton("Add map layer", self)

        ## Widget: Label for contact info
        self.contact_label = QLabel(
            "Plugin developed by <a href=\"https://claire-richardson.com\">Claire Richardson</a>. "
            "Questions or feedback can be directed to crricha5@asu.edu."
        )
        self.contact_label.setTextFormat(Qt.TextFormat.RichText)
        self.contact_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        self.contact_label.setOpenExternalLinks(True)
        

        #######################
        # DEFINE WIDGET SIGNALS
        #######################
        ## signal for header template button
        self.header_template_button.clicked.connect(self.add_header_template)

        ## signal for refreshing the dialog
        self.refresh_button.clicked.connect(self.reset_interface)

        ## signal for when the import type is selected
        self.import_type_dropdown.currentTextChanged.connect(self.update_import_type)

        ## signal for when the map layer import button is clicked
        self.map_layer_load_button.clicked.connect(self.import_from_map_layer)

        ## signal to list the appropriate checkboxes for headers to retain
        self.map_layer_type_dropdown.currentTextChanged.connect(self.add_checkboxes)
        self.map_layer_import_name_dropdown.currentIndexChanged.connect(self.update_map_layer_field_dropdowns)

        ## signal for when the input file browser button is clicked (activate method/slot .load_input_file)
        self.input_file_selector_button.clicked.connect(self.select_file)

        ## signal for when the upload file button is pushed
        self.header_content_definition_load_button.clicked.connect(self.load_input_file)

        ## signal for when the autoparse button is pushed (activate method/slot .autoparse)
        self.autoparse_button.clicked.connect(self.autoparse)

        ## signal for when the SEG specification dropdown is changed (activate method/slot .update_data_parser_headers)
        self.seg_spec_dropdown.currentTextChanged.connect(self.update_data_parser_headers)
        
        ## signal for when the input file browser button is clicked (activate method/slot .parse_data)
        self.data_parser_button.clicked.connect(self.parse_data)
        
        ## signal for when the remove column button is pushed (activate method/slot .remove_column)
        self.remove_column_button.clicked.connect(self.remove_column)

        ## signal for when the add map layer button is pushed (adds a map layer to the QGIS project (activate method/slot .add_map_layer))
        self.plotting_button.clicked.connect(self.add_map_layer)

        ## signal for when the save file button is pushed (activate method/slot .)
        self.output_button.clicked.connect(self.save_new_file)
        

        ##################
        # DESIGN UI LAYOUT
        ##################
        ## Set main vertical layout
        main_layout = QVBoxLayout()
        
        ## Title and subtitle frame
        self.frame_title = QFrame(self)
        frame_title_layout = QVBoxLayout()
        frame_title_layout.addWidget(self.window_title)
        frame_title_layout.addWidget(self.window_title_label)
        self.frame_title.setLayout(frame_title_layout)
        main_layout.addWidget(self.frame_title)


        ## add input file selector frame
        # create main input file selector frame and vertical layout
        self.frame_input_selector = QFrame(self)
        frame_input_selector_layout = QVBoxLayout()
        frame_input_selector_layout.setContentsMargins(20, 0, 0, 0)
        #
        # subframe for selecting import type
        frame_input_selector_import_type = QFrame(self)
        frame_input_selector_import_type_layout = QHBoxLayout()
        frame_input_selector_import_type_layout.setContentsMargins(0, 0, 0, 0)
        frame_input_selector_import_type_layout.addWidget(self.import_type_label)
        frame_input_selector_import_type_layout.addWidget(self.import_type_dropdown)
        frame_input_selector_import_type_layout.addStretch()
        frame_input_selector_import_type.setLayout(frame_input_selector_import_type_layout)
        # 
        # v
        # subframe for adding a map layer
        self.frame_input_selector_map_layer = QFrame(self)
        self.frame_input_selector_map_layer.setVisible(False)
        frame_input_selector_map_layer_layout = QVBoxLayout()
        frame_input_selector_map_layer_layout.setContentsMargins(10, 0, 0, 0)
        #
        frame_input_selector_map_layer_dropdown = QFrame(self)
        frame_input_selector_map_layer_dropdown_layout = QHBoxLayout()
        frame_input_selector_map_layer_dropdown_layout.setContentsMargins(0, 0, 0, 0)
        frame_input_selector_map_layer_dropdown_layout.setSpacing(4)
        frame_input_selector_map_layer_dropdown_layout.addWidget(self.map_layer_import_name_label)
        frame_input_selector_map_layer_dropdown_layout.addWidget(self.map_layer_import_name_dropdown)
        frame_input_selector_map_layer_dropdown_layout.addStretch()
        frame_input_selector_map_layer_dropdown.setLayout(frame_input_selector_map_layer_dropdown_layout)
        #
        frame_input_selector_map_layer_filetype_dropdown = QFrame(self)
        frame_input_selector_map_layer_filetype_dropdown_layout = QHBoxLayout()
        frame_input_selector_map_layer_filetype_dropdown_layout.setContentsMargins(0, 0, 0, 0)
        frame_input_selector_map_layer_filetype_dropdown_layout.setSpacing(4)
        frame_input_selector_map_layer_filetype_dropdown_layout.addWidget(self.map_layer_type_label)
        frame_input_selector_map_layer_filetype_dropdown_layout.addWidget(self.map_layer_type_dropdown)
        frame_input_selector_map_layer_filetype_dropdown_layout.addStretch()
        frame_input_selector_map_layer_filetype_dropdown.setLayout(frame_input_selector_map_layer_filetype_dropdown_layout)
        #
        frame_input_selector_map_layer_crs_dropdown = QFrame(self)
        frame_input_selector_map_layer_crs_dropdown_layout = QHBoxLayout()
        frame_input_selector_map_layer_crs_dropdown_layout.setContentsMargins(0, 0, 0, 0)
        frame_input_selector_map_layer_crs_dropdown_layout.setSpacing(4)
        frame_input_selector_map_layer_crs_dropdown_layout.addWidget(self.map_layer_crs_label)
        frame_input_selector_map_layer_crs_dropdown_layout.addWidget(self.map_layer_crs_dropdown)
        frame_input_selector_map_layer_crs_dropdown_layout.addStretch()
        frame_input_selector_map_layer_crs_dropdown.setLayout(frame_input_selector_map_layer_crs_dropdown_layout)
        #
        frame_map_layer_fields = QFrame(self)
        frame_map_layer_fields_layout = QHBoxLayout()
        frame_map_layer_fields_layout.setContentsMargins(0, 0, 0, 0)
        frame_map_layer_fields_layout.setSpacing(4)
        #
        self.frame_map_layer_fields_local = QFrame(self)
        self.frame_map_layer_fields_local_layout = QVBoxLayout()
        self.frame_map_layer_fields_local_layout.setContentsMargins(10, 0, 0, 0)
        self.frame_map_layer_fields_local_layout.setSpacing(4)
        self.frame_map_layer_fields_local_layout.addWidget(self.map_layer_fields_heading)
        self.map_layer_field_checkboxes = []
        self.map_layer_field_labels = []
        self.map_layer_field_dropdowns = []
        self.map_layer_field_dropdowns_by_header = {}
        self.frame_map_layer_fields_local.setLayout(self.frame_map_layer_fields_local_layout)
        #
        self.frame_map_layer_fields_qgis = QFrame(self)
        self.frame_map_layer_fields_qgis_layout = QVBoxLayout()
        self.frame_map_layer_fields_qgis_layout.setContentsMargins(0, 0, 0, 0)
        self.frame_map_layer_fields_qgis_layout.setSpacing(4)
        self.frame_map_layer_fields_qgis_layout.addWidget(self.map_layer_attributes_heading)
        self.frame_map_layer_fields_qgis.setLayout(self.frame_map_layer_fields_qgis_layout)
        #
        frame_map_layer_fields_layout.addWidget(
            self.frame_map_layer_fields_local,
            alignment=Qt.AlignmentFlag.AlignLeft
        )
        frame_map_layer_fields_layout.addWidget(
            self.frame_map_layer_fields_qgis,
            alignment=Qt.AlignmentFlag.AlignLeft
        )
        frame_map_layer_fields_layout.addStretch()
        frame_map_layer_fields.setLayout(frame_map_layer_fields_layout)
        self.add_checkboxes()
        #
        frame_input_selector_map_layer_layout.addWidget(frame_input_selector_map_layer_dropdown)
        frame_input_selector_map_layer_layout.addWidget(frame_input_selector_map_layer_filetype_dropdown)
        frame_input_selector_map_layer_layout.addWidget(frame_input_selector_map_layer_crs_dropdown)
        frame_input_selector_map_layer_layout.addWidget(frame_map_layer_fields)
        frame_input_selector_map_layer_layout.addWidget(self.map_layer_load_button, alignment = Qt.AlignmentFlag.AlignLeft)
        frame_input_selector_map_layer_layout.setSpacing(0)
        frame_input_selector_map_layer_layout.addStretch()
        self.frame_input_selector_map_layer.setLayout(frame_input_selector_map_layer_layout)
        # ^
        # v
        # subframe for upload file selector controls
        self.frame_input_selector_upload = QFrame(self)
        self.frame_input_selector_upload.setVisible(True)
        frame_input_selector_upload_layout = QVBoxLayout()
        frame_input_selector_upload_layout.setContentsMargins(10, 0, 0, 0)
        # 
        # sub subframe for input file selector dialog box
        frame_input_selector_upload_dialog = QFrame(self)
        frame_input_selector_upload_dialog_layout = QHBoxLayout()
        frame_input_selector_upload_dialog_layout.setContentsMargins(0, 0, 0, 0)
        frame_input_selector_upload_dialog_layout.setSpacing(4)
        frame_input_selector_upload_dialog_layout.addWidget(self.input_file_selector_label)
        frame_input_selector_upload_dialog_layout.addWidget(self.input_file_selector_line)
        frame_input_selector_upload_dialog_layout.addWidget(self.input_file_selector_button)
        frame_input_selector_upload_dialog_layout.addStretch()
        frame_input_selector_upload_dialog.setLayout(frame_input_selector_upload_dialog_layout)
        #
        # sub subframe for input file header content type definition
        frame_input_selector_upload_header_type_def = QFrame(self)
        frame_input_selector_upload_header_type_def_layout = QHBoxLayout()
        frame_input_selector_upload_header_type_def_layout.setContentsMargins(0, 0, 0, 0)
        frame_input_selector_upload_header_type_def_layout.setSpacing(4)
        frame_input_selector_upload_header_type_def_layout.addWidget(self.header_content_definition_type_label)
        frame_input_selector_upload_header_type_def_layout.addWidget(self.header_content_definition_type_dropdown)
        frame_input_selector_upload_header_type_def_layout.addStretch()
        frame_input_selector_upload_header_type_def.setLayout(frame_input_selector_upload_header_type_def_layout)
        #
        # sub subframe for input file header content value definition
        frame_input_selector_upload_header_value_def = QFrame(self)
        frame_input_selector_upload_header_value_def_layout = QHBoxLayout()
        frame_input_selector_upload_header_value_def_layout.setContentsMargins(0, 0, 0, 0)
        frame_input_selector_upload_header_value_def_layout.setSpacing(4)
        frame_input_selector_upload_header_value_def_layout.addWidget(self.header_content_definition_value_label)
        frame_input_selector_upload_header_value_def_layout.addWidget(self.header_content_definition_value_line)
        frame_input_selector_upload_header_value_def_layout.addStretch()
        frame_input_selector_upload_header_value_def.setLayout(frame_input_selector_upload_header_value_def_layout)
        #
        frame_input_selector_upload_layout.addWidget(frame_input_selector_upload_dialog)
        frame_input_selector_upload_layout.addWidget(frame_input_selector_upload_header_type_def)
        frame_input_selector_upload_layout.addWidget(frame_input_selector_upload_header_value_def)
        frame_input_selector_upload_layout.addWidget(self.header_content_definition_load_button, alignment = Qt.AlignmentFlag.AlignLeft)
        frame_input_selector_upload_layout.setSpacing(0)
        frame_input_selector_upload_layout.addStretch()
        self.frame_input_selector_upload.setLayout(frame_input_selector_upload_layout)
        # ^
        #
        frame_input_selector_layout.addWidget(self.input_file_label)
        frame_input_selector_layout.addWidget(self.refresh_button, alignment=Qt.AlignmentFlag.AlignLeft)
        frame_input_selector_layout.addWidget(frame_input_selector_import_type)
        frame_input_selector_layout.addWidget(self.frame_input_selector_map_layer, alignment=Qt.AlignmentFlag.AlignTop)
        frame_input_selector_layout.addWidget(self.frame_input_selector_upload, alignment=Qt.AlignmentFlag.AlignTop)
        self.frame_input_selector.setLayout(frame_input_selector_layout)
        main_layout.addWidget(self.frame_input_selector)


        # frame1: holds preview widgets
        ## define main frame 3 (horizontal layout for preview boxes)
        self.frame1 = QFrame(self)
        frame1_layout = QHBoxLayout()
        #
        ## left frame (header)
        self.frame1_left = QFrame(self)
        frame1_left_layout = QVBoxLayout()
        frame1_left_layout.addWidget(self.header_label)
        frame1_left_layout.addWidget(self.header_doc_label)
        frame1_left_layout.addWidget(self.header_template_button, alignment=Qt.AlignmentFlag.AlignLeft)
        frame1_left_layout.addWidget(self.header_text)
        self.frame1_left.setLayout(frame1_left_layout)
        #
        ## right frame (raw data)
        self.frame1_right = QFrame(self)
        frame1_right_layout = QVBoxLayout()
        frame1_right_layout.addWidget(self.data_columnized_title)
        frame1_right_layout.addWidget(self.data_columnized_label)
        frame1_right_layout.addWidget(self.data_columnized_text)
        self.frame1_right.setLayout(frame1_right_layout)
        #
        ## add everything to the main frame1
        frame1_layout.addWidget(self.frame1_left)
        frame1_layout.addWidget(self.frame1_right)
        self.frame1.setLayout(frame1_layout)
        main_layout.addWidget(self.frame1)
        
        
        # frame_parse_table: holds data parser title
        self.frame_parse_table = QFrame(self)
        frame_parse_table_layout = QVBoxLayout()
        frame_parse_table_layout.setContentsMargins(20, 0, 20, 0)
        frame_parse_table_layout.setSpacing(2)
        frame_parse_table_layout.addWidget(self.data_parser_title)
        frame_parse_table_layout.addWidget(self.data_parser_label)
        frame_parse_table_layout.addWidget(self.data_parser_table)
        self.frame_parse_table.setLayout(frame_parse_table_layout)
        main_layout.addWidget(self.frame_parse_table)



        # frame_parse: main horizontal frame for all data parser controls, including auto prase and manual parse
        self.frame_parse = QFrame(self)
        frame_parse_layout = QHBoxLayout()
        frame_parse_layout.setContentsMargins(20, 0, 20, 0)
        frame_parse_layout.setSpacing(8)
        #
        ## frame_parse_autoparse: holds auto parse controls
        self.frame_parse_autoparse = QFrame(self)
        frame_parse_autoparse_layout = QVBoxLayout()
        frame_parse_autoparse_layout.setContentsMargins(0, 0, 0, 0)
        frame_parse_autoparse_layout.setSpacing(2)
        ###
        ### frame_parse_autoparse_dropdown
        self.frame_parse_autoparse_dropdown = QFrame(self)
        frame_parse_autoparse_dropdown_layout = QHBoxLayout()
        frame_parse_autoparse_dropdown_layout.setContentsMargins(0, 0, 0, 0)
        frame_parse_autoparse_dropdown_layout.setSpacing(4)
        frame_parse_autoparse_dropdown_layout.addWidget(self.seg_spec_dropdown_label)
        frame_parse_autoparse_dropdown_layout.addWidget(self.seg_spec_dropdown, alignment = Qt.AlignmentFlag.AlignLeft)
        self.frame_parse_autoparse_dropdown.setLayout(frame_parse_autoparse_dropdown_layout)
        ###
        ### frame_parse_autoparse_lat_lon
        self.frame_parse_autoparse_lat_lon = QFrame(self)
        frame_parse_autoparse_lat_lon_layout = QHBoxLayout()
        frame_parse_autoparse_lat_lon_layout.setContentsMargins(0, 0, 0, 0)
        frame_parse_autoparse_lat_lon_layout.setSpacing(4)
        frame_parse_autoparse_lat_lon_layout.addWidget(self.lat_lon_decimal_label)
        frame_parse_autoparse_lat_lon_layout.addWidget(self.lat_lon_decimal_box, alignment = Qt.AlignmentFlag.AlignLeft)
        self.frame_parse_autoparse_lat_lon.setLayout(frame_parse_autoparse_lat_lon_layout)
        ##
        ## add title, file type dropdown, lat/lon dec box, and auto parse button to frame_parse_autoparse_layout, and add that to frame_parse_layout
        frame_parse_autoparse_layout.addWidget(self.auto_parser_title)
        frame_parse_autoparse_layout.addWidget(self.frame_parse_autoparse_dropdown)
        frame_parse_autoparse_layout.addWidget(self.frame_parse_autoparse_lat_lon)
        frame_parse_autoparse_layout.addWidget(self.autoparse_button, alignment = Qt.AlignmentFlag.AlignLeft)
        self.frame_parse_autoparse.setLayout(frame_parse_autoparse_layout)
        frame_parse_layout.addWidget(self.frame_parse_autoparse, alignment=Qt.AlignmentFlag.AlignTop)
        ##
        # now, add manual parse controls.
        ## frame_parse_manual: holds manual parse controls
        self.frame_parse_manual = QFrame(self)
        frame_parse_manual_layout = QVBoxLayout()
        frame_parse_manual_layout.setContentsMargins(0, 0, 0, 0)
        frame_parse_manual_layout.setSpacing(2)
        ##
        ### frame_parse_manual_header
        self.frame_parse_manual_header = QFrame(self)
        frame_parse_manual_header_layout = QHBoxLayout()
        frame_parse_manual_header_layout.setContentsMargins(0, 0, 0, 0)
        frame_parse_manual_header_layout.setSpacing(4)
        frame_parse_manual_header_layout.addWidget(self.data_parser_headers_label)
        frame_parse_manual_header_layout.addWidget(self.data_parser_headers, alignment = Qt.AlignmentFlag.AlignLeft)
        self.frame_parse_manual_header.setLayout(frame_parse_manual_header_layout)
        ###
        ### frame_parse_manual_start
        self.frame_parse_manual_start = QFrame(self)
        frame_parse_manual_start_layout = QHBoxLayout()
        frame_parse_manual_start_layout.setContentsMargins(0, 0, 0, 0)
        frame_parse_manual_start_layout.setSpacing(4)
        frame_parse_manual_start_layout.addWidget(self.data_parser_headers_start_label)
        frame_parse_manual_start_layout.addWidget(self.data_parser_headers_start_box, alignment = Qt.AlignmentFlag.AlignLeft)
        self.frame_parse_manual_start.setLayout(frame_parse_manual_start_layout)
        ###
        ### frame_parse_manual_end
        self.frame_parse_manual_end = QFrame(self)
        frame_parse_manual_end_layout = QHBoxLayout()
        frame_parse_manual_end_layout.setContentsMargins(0, 0, 0, 0)
        frame_parse_manual_end_layout.setSpacing(4)
        frame_parse_manual_end_layout.addWidget(self.data_parser_headers_end_label)
        frame_parse_manual_end_layout.addWidget(self.data_parser_headers_end_box, alignment = Qt.AlignmentFlag.AlignLeft)
        self.frame_parse_manual_end.setLayout(frame_parse_manual_end_layout)
        ###
        ### frame_parse_manual_decimal
        self.frame_parse_manual_decimal = QFrame(self)
        frame_parse_manual_decimal_layout = QHBoxLayout()
        frame_parse_manual_decimal_layout.setContentsMargins(0, 0, 0, 0)
        frame_parse_manual_decimal_layout.setSpacing(4)
        frame_parse_manual_decimal_layout.addWidget(self.data_parser_headers_decimal_label)
        frame_parse_manual_decimal_layout.addWidget(self.data_parser_headers_decimal_box, alignment = Qt.AlignmentFlag.AlignLeft)
        self.frame_parse_manual_decimal.setLayout(frame_parse_manual_decimal_layout)
        ##
        ## add title, controls, and manual add button to the manual parse layout/frame, and then add the manual parse frame to the main parse layout/frame
        frame_parse_manual_layout.addWidget(self.manual_parser_title)
        frame_parse_manual_layout.addWidget(self.frame_parse_manual_header)
        frame_parse_manual_layout.addWidget(self.frame_parse_manual_start)
        frame_parse_manual_layout.addWidget(self.frame_parse_manual_end)
        frame_parse_manual_layout.addWidget(self.frame_parse_manual_decimal)
        frame_parse_manual_layout.addWidget(self.data_parser_button, alignment = Qt.AlignmentFlag.AlignLeft)
        self.frame_parse_manual.setLayout(frame_parse_manual_layout)
        frame_parse_layout.addWidget(self.frame_parse_manual, alignment=Qt.AlignmentFlag.AlignTop)
        ##
        #
        self.frame_parse.setLayout(frame_parse_layout)
        main_layout.addWidget(self.frame_parse)


        # frame_attribute_table holds attribute table
        self.frame_attribute_table = QFrame(self)
        frame_attribute_table_layout = QVBoxLayout()
        frame_attribute_table_layout.addWidget(self.remove_column_button, alignment = Qt.AlignmentFlag.AlignLeft)
        frame_attribute_table_layout.addWidget(self.data_attribute_table_title)
        frame_attribute_table_layout.addWidget(self.data_attribute_table)
        frame_attribute_table_layout.addWidget(self.plotting_button, alignment = Qt.AlignmentFlag.AlignLeft)
        self.frame_attribute_table.setLayout(frame_attribute_table_layout)
        main_layout.addWidget(self.frame_attribute_table)
        
    
        # framez: holds input and output file selector/dialog box widgets
        self.frame_out = QFrame(self)
        frame_out_layout = QHBoxLayout()
        frame_out_layout.addWidget(self.output_label)
        frame_out_layout.addWidget(self.output_line)
        frame_out_layout.addWidget(self.output_button)
        frame_out_layout.addWidget(self.csv_save_checkbox)
        self.frame_out.setLayout(frame_out_layout)
        main_layout.addWidget(self.frame_out)

        # frame for contact information label
        self.frame_contact = QFrame(self)
        frame_contact_layout = QVBoxLayout()
        frame_contact_layout.addWidget(self.contact_label)
        self.frame_contact.setLayout(frame_contact_layout)
        main_layout.addWidget(self.frame_contact)
        
        # Add all frames to the main layout
        container = QWidget()
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(container)
        container.setLayout(main_layout)
        # self.setCentralWidget(container)
        self.setCentralWidget(scroll_area)

    #################
    ### FUNCTIONS ###
    #################

    # Basic functions (not signals):
    # Define the method to calculate the number of header lines based on the header content definition type and value.
    def calculate_header(self):
        header_indicator_type = self.header_content_definition_type_dropdown.currentText()
        header_lines = 0
        if header_indicator_type == "Symbol/Letter":
            header_indicator = str(self.header_content_definition_value_line.text())
            with open(self.input_file_selector_line.text(), "r") as input_file:
                for line in input_file:
                    if line[0] == header_indicator:
                        header_lines += 1
                    else:
                        break
        else:
            header_lines = int(self.header_content_definition_value_line.text())
        return header_lines

    # Define a function to manage latitude and longitude value conversions
    def lat_lon_naming(self, header, value):
        '''`header`:
            type: string. description: name of the data header associated with the value
           `value`:
            type: string. description: string of numerical values associated with the header
           purpose:
            function to convert latitude and longitude values with implicit decimal points and letter indicators to strings with decimal values.
        '''
        d = int(self.lat_lon_decimal_box.text())
        if (header in lat_header_possibilities) and ('S' in value or 'N' in value):
            if 'S' in value and '-' not in value:
                val = f'-{value[:-1]}'
            else:
                val = value[:-1]
            val = f'{val[:-d]}.{val[-d:]}'

        if (header in lon_header_possibilities) and ('W' in value or 'E' in value):
            if 'W' in value and '-' not in value:
                val = f'-{value[:-1]}'
            else:
                val = value[:-1]
            val = f'{val[:-d]}.{val[-d:]}'

        return val

    ##########
    # Signals:
    ##########
    def show_mandatory_information_dialog(self, _link=None):
        dialog = QDialog(self)
        dialog.setWindowTitle("SEG P1 header information")
        layout = QVBoxLayout(dialog)
        information = QLabel(
            "<ol>"
            "<li><b>Area information</b> - survey name/area, license block number(s).</li>"
            "<li><b>Client information</b> - client operator, geophysical contractor, "
            "navigation/positioning acquisition contractor, navigation/positioning "
            "processing contractor, survey dates.</li>"
            "<li><b>Positioning information</b> - all positioning systems employed, "
            "description of point mapped (e.g., center of seismic source array) with "
            "offset distance from the antenna/sensor or navigation/positioning "
            "reference point.</li>"
            "<li><b>Geodetic information</b> - ellipsoid name, if recognized in the "
            "U.S. Department of Defense World Geodetic System 1972 (WGS 72); otherwise "
            "ellipsoid semi-major axis and flattening. Datum name and all parameters "
            "used for datum transformation if satellite fixes (or other system fixes) "
            "were shifted from WGS 72 (or other datum) to a local datum (e.g., from "
            "WGS 72 to NAD 27, dx = +22m, dy = -157m, dx = -176m). Also, include "
            "reference source of geodetic information (government agency, institution, "
            "or company providing information).</li>"
            "<li><b>Projection information</b> - map projection name, standard Universal "
            "Transverse Mercator (UTM) zone or central meridian, or the following if not "
            "UTM: (1) name of projection, (2) origin of grid with longitude of origin "
            "and false Easting, and latitude of origin with false Northing, (3) standard "
            "parallels if Lambert projection, (4) origin of longitude if not Greenwich, "
            "and (5) scale factor and location(s) for which scale is defined.</li>"
            "</ol>"
        )
        information.setWordWrap(True)
        information.setTextFormat(Qt.TextFormat.RichText)
        layout.addWidget(information)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, parent=dialog)
        buttons.rejected.connect(dialog.reject)
        buttons.accepted.connect(dialog.accept)
        layout.addWidget(buttons)
        dialog.resize(600, 400)
        dialog.exec()

    def add_header_template(self):
        self.header_text.insertPlainText("H Generated by Seismic Positioning Data Manager (QGIS plugin)\n") # 1
        self.header_text.insertPlainText("H Area information:\n") # 2
        self.header_text.insertPlainText("H Client:\n") # 3
        if self.import_type_dropdown.currentText() == "Map layer":
            selected_crs_name = self.map_layer_crs_dropdown.currentText()
            selected_crs = QgsCoordinateReferenceSystem(
                self.map_layer_crs_options[selected_crs_name]
            )
            geographic_crs = selected_crs.toGeographicCrs()
            datum_name = (
                geographic_crs.description()
                if geographic_crs.isValid()
                else selected_crs.description()
            )
            self.header_text.insertPlainText(f"H Datum: {datum_name}\n") # 4
            self.header_text.insertPlainText(
                f"H Projection: {selected_crs_name}\n"
            ) # 5
        else:
            self.header_text.insertPlainText("H Datum:\n") # 4
            self.header_text.insertPlainText("H Projection:\n") # 5
        self.header_text.insertPlainText("H Positioning information:\n") # 6
        for i in range(14):
            self.header_text.insertPlainText(f"H\n")

    def reset_interface(self):
        self.import_type_dropdown.setCurrentIndex(0)
        self.update_import_type(self.import_type_dropdown.currentText())
        self.map_layer_type_dropdown.setCurrentIndex(0)
        self.update_map_layer_dropdown()

        self.input_file_selector_line.clear()
        self.header_content_definition_type_dropdown.setCurrentIndex(0)
        self.header_content_definition_value_line.clear()
        self.header_text.clear()
        self.data_columnized_text.clear()

        self.data_parser_table.clear()
        self.data_parser_table.setRowCount(0)
        self.data_parser_table.setColumnCount(0)
        self.seg_spec_dropdown.setCurrentIndex(0)
        self.update_data_parser_headers()
        self.lat_lon_decimal_box.clear()
        self.data_parser_headers_start_box.clear()
        self.data_parser_headers_end_box.clear()
        self.data_parser_headers_decimal_box.clear()

        self.data_attribute_table.clear()
        self.data_attribute_table.setRowCount(0)
        self.data_attribute_table.setColumnCount(0)
        self.output_line.clear()
        self.csv_save_checkbox.setChecked(False)

    def update_import_type(self, import_type):
        self.frame_input_selector_map_layer.setVisible(import_type == "Map layer")
        self.frame_input_selector_upload.setVisible(import_type == "File upload")
        self.frame_parse_table.setVisible(import_type == "File upload")
        self.frame_parse.setVisible(import_type == "File upload")
        if import_type == "Map layer":
            self.update_map_layer_dropdown()
            self.update_map_layer_crs_options()

    def update_map_layer_crs_options(self):
        for crs_label in list(self.map_layer_crs_options):
            if crs_label.startswith("Project CRS - "):
                del self.map_layer_crs_options[crs_label]

        project_label = None
        project_crs = QgsProject.instance().crs()
        if project_crs.isValid():
            crs_authid = project_crs.authid()
            crs_description = project_crs.description()
            if crs_authid:
                project_label = f"Project CRS - {crs_description} ({crs_authid})"
                project_identifier = crs_authid
            else:
                project_label = f"Project CRS - {crs_description}"
                project_identifier = project_crs.toWkt()
            self.map_layer_crs_options[project_label] = project_identifier

        self.map_layer_crs_dropdown.clear()
        self.map_layer_crs_dropdown.addItems(list(self.map_layer_crs_options))
        if project_label:
            project_index = self.map_layer_crs_dropdown.findText(project_label)
            if project_index >= 0:
                self.map_layer_crs_dropdown.setCurrentIndex(project_index)

    def update_map_layer_dropdown(self):
        dropdown = self.map_layer_import_name_dropdown
        point_layers = [
            layer
            for layer in QgsProject.instance().mapLayers().values()
            if (
                isinstance(layer, QgsVectorLayer)
                and layer.isValid()
                and layer.geometryType() == QgsWkbTypes.PointGeometry
            )
        ]

        dropdown.clear()
        if not point_layers:
            dropdown.addItem("No point layers available")
            dropdown.setEnabled(False)
            return

        dropdown.setEnabled(True)
        for layer in point_layers:
            dropdown.addItem(layer.name(), layer.id())

    def add_checkboxes(self, seg_file_type=None):
        if seg_file_type is None:
            seg_file_type = self.map_layer_type_dropdown.currentText()

        while self.frame_map_layer_fields_local_layout.count() > 1:
            item = self.frame_map_layer_fields_local_layout.takeAt(1)
            if item.widget() is not None:
                item.widget().deleteLater()
        while self.frame_map_layer_fields_qgis_layout.count() > 1:
            item = self.frame_map_layer_fields_qgis_layout.takeAt(1)
            if item.widget() is not None:
                item.widget().deleteLater()

        self.map_layer_field_checkboxes.clear()
        self.map_layer_field_labels.clear()
        self.map_layer_field_dropdowns.clear()
        self.map_layer_field_dropdowns_by_header.clear()
        self.map_layer_available_fields = self.get_non_null_map_layer_field_names()

        for header in seg_header_specs[seg_file_type]:
            row = QFrame(self.frame_map_layer_fields_local)
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(0, 0, 0, 0)
            row_layout.setSpacing(4)

            checkbox = QCheckBox(row)
            checkbox.setChecked(header in {"Latitude", "Longitude"})
            label = QLabel(header, row)
            row_layout.addWidget(checkbox)
            row_layout.addWidget(label)
            row_layout.addStretch()

            self.frame_map_layer_fields_local_layout.addWidget(row)
            self.map_layer_field_checkboxes.append(checkbox)
            self.map_layer_field_labels.append(label)

            if header in {"Latitude", "Longitude"}:
                placeholder = QWidget(self.frame_map_layer_fields_qgis)
                placeholder.setFixedHeight(row.sizeHint().height())
                self.frame_map_layer_fields_qgis_layout.addWidget(placeholder)
                continue

            attribute_dropdown = QComboBox(self.frame_map_layer_fields_qgis)
            attribute_dropdown.addItem("")
            attribute_dropdown.addItems(self.map_layer_available_fields)
            attribute_dropdown.setCurrentIndex(0)
            attribute_dropdown.currentTextChanged.connect(
                self.update_map_layer_field_dropdown_options
            )
            self.frame_map_layer_fields_qgis_layout.addWidget(attribute_dropdown)
            self.map_layer_field_dropdowns.append(attribute_dropdown)
            self.map_layer_field_dropdowns_by_header[header] = attribute_dropdown

    def get_non_null_map_layer_field_names(self):
        layer_id = self.map_layer_import_name_dropdown.currentData()
        layer = QgsProject.instance().mapLayer(layer_id) if layer_id else None
        if not isinstance(layer, QgsVectorLayer) or not layer.isValid():
            return []

        fields = layer.fields()
        non_null_field_indexes = set()
        for feature in layer.getFeatures():
            for field_index in range(len(fields)):
                if field_index in non_null_field_indexes:
                    continue
                value = feature.attribute(field_index)
                is_null = getattr(value, "isNull", None)
                if value is not None and not (callable(is_null) and is_null()):
                    non_null_field_indexes.add(field_index)
            if len(non_null_field_indexes) == len(fields):
                break

        return [
            field.name()
            for field_index, field in enumerate(fields)
            if field_index in non_null_field_indexes
        ]

    def update_map_layer_field_dropdowns(self, _index=None):
        self.map_layer_available_fields = self.get_non_null_map_layer_field_names()
        self.update_map_layer_field_dropdown_options()

    def update_map_layer_field_dropdown_options(self, _selected_text=None):
        selections = [dropdown.currentText() for dropdown in self.map_layer_field_dropdowns]
        for dropdown_index, dropdown in enumerate(self.map_layer_field_dropdowns):
            selection = selections[dropdown_index]
            selected_by_others = {
                other_selection
                for other_index, other_selection in enumerate(selections)
                if other_index != dropdown_index and other_selection
            }

            signals_were_blocked = dropdown.blockSignals(True)
            dropdown.clear()
            dropdown.addItem("")
            dropdown.addItems(
                [
                    field_name
                    for field_name in self.map_layer_available_fields
                    if field_name not in selected_by_others
                ]
            )
            if (
                selection in self.map_layer_available_fields
                and selection not in selected_by_others
            ):
                dropdown.setCurrentText(selection)
            else:
                dropdown.setCurrentIndex(0)
            dropdown.blockSignals(signals_were_blocked)

    def select_file(self):
        # grab the file name
        fin = QFileDialog.getOpenFileName(self, "Open File", "", "Positioning files (*.sp1 *.sps *.rps *.csv *.txt);;All Files (*)")
        self.input_file_selector_line.setText(fin[0])

    # Define the method/slot for when the input file (fin_button) is clicked (opens dialog box):
    def load_input_file(self):
        # first, get the file header content information
        header_lines = self.calculate_header()

        input_file_path = self.input_file_selector_line.text()

        # if a file is selected (i.e., if the user doesn't hit "cancel") load the input file and do some initial parsing (print header and initial data preview)
        if len(input_file_path) > 0:

            # read and print the header information to the header text box            
            # open the input .sp1 file and read all lines
            with open(input_file_path, "r") as input_file:
                header_line_no = 0
                input_file_lines = input_file.readlines()
                
                table_data = []
                # loop through each line and parse, print previews accordingly
                for line in input_file_lines:

                    # First, if the line is a header line, print it in the header preview text box.
                    if header_line_no < header_lines:
                        self.header_text.insertPlainText(f"{line}")
                        header_line_no += 1

                    # then, print the remaining lines as they are (raw) in the raw data preview text box
                    else:
                        self.data_columnized_text.insertPlainText(line)
                        table_data.append(line)

                self.data_parser_table.setRowCount(len(table_data))
                self.data_parser_table.setColumnCount(len(table_data[0]))
                for data_line in range(len(table_data)):
                    for data_item in range(len(table_data[data_line])):
                        self.data_parser_table.setItem(data_line, data_item, QTableWidgetItem((table_data[data_line][data_item])))

                for data_item in range(len(table_data[0])):
                    self.data_parser_table.setColumnWidth(data_item, 1)
                    
                self.data_attribute_table.setRowCount(len(table_data))
                
        else:
            return

    def import_from_map_layer(self):
        project = QgsProject.instance()
        layer_id = self.map_layer_import_name_dropdown.currentData()
        layer = project.mapLayer(layer_id) if layer_id else None
        if (
            not isinstance(layer, QgsVectorLayer)
            or not layer.isValid()
            or layer.geometryType() != QgsWkbTypes.PointGeometry
        ):
            QMessageBox.warning(
                self,
                "Cannot load map layer",
                "Select a valid point layer from the map layer dropdown."
            )
            return

        if not layer.crs().isValid():
            QMessageBox.warning(
                self,
                "Cannot load map layer",
                "The selected point layer does not have a valid coordinate reference system."
            )
            return

        selected_headers = []
        selected_layer_fields = {}
        for checkbox, label in zip(
            self.map_layer_field_checkboxes,
            self.map_layer_field_labels
        ):
            if not checkbox.isChecked():
                continue

            header = label.text()
            selected_headers.append(header)
            if header in {"Latitude", "Longitude"}:
                continue

            attribute_dropdown = self.map_layer_field_dropdowns_by_header[header]
            attribute_name = attribute_dropdown.currentText()
            if not attribute_name:
                QMessageBox.warning(
                    self,
                    "Cannot load map layer",
                    f"Choose a QGIS attribute for '{header}' or uncheck that header."
                )
                return
            selected_layer_fields[header] = attribute_name

        if not selected_headers:
            QMessageBox.warning(
                self,
                "Cannot load map layer",
                "Select at least one header to load."
            )
            return

        coordinate_headers = {"Latitude", "Longitude"}
        selected_crs_name = self.map_layer_crs_dropdown.currentText()
        coordinate_crs = QgsCoordinateReferenceSystem(
            self.map_layer_crs_options[selected_crs_name]
        )
        if not coordinate_crs.isValid():
            QMessageBox.warning(
                self,
                "Cannot load map layer",
                f"The selected output CRS is not available in QGIS: {selected_crs_name}"
            )
            return
        coordinate_transform = QgsCoordinateTransform(
            layer.crs(),
            coordinate_crs,
            project
        )

        data_rows = []
        skipped_feature_count = 0

        try:
            for feature in layer.getFeatures():
                geometry = feature.geometry()
                if geometry.isNull() or geometry.isEmpty():
                    skipped_feature_count += 1
                    continue

                feature_values = {}
                for header, attribute_name in selected_layer_fields.items():
                    value = feature.attribute(attribute_name)
                    is_null = getattr(value, "isNull", None)
                    feature_values[header] = (
                        ""
                        if value is None or (callable(is_null) and is_null())
                        else self.format_map_layer_value(header, value)
                    )

                points = geometry.asMultiPoint() if geometry.isMultipart() else [geometry.asPoint()]
                for point in points:
                    row_values = feature_values.copy()
                    if coordinate_headers.intersection(selected_headers):
                        transformed_point = coordinate_transform.transform(
                            QgsPointXY(point.x(), point.y())
                        )
                        if "Latitude" in selected_headers:
                            row_values["Latitude"] = self.format_map_layer_value(
                                "Latitude",
                                transformed_point.y()
                            )
                        if "Longitude" in selected_headers:
                            row_values["Longitude"] = self.format_map_layer_value(
                                "Longitude",
                                transformed_point.x()
                            )
                    data_rows.append([row_values[header] for header in selected_headers])
        except ValueError as error:
            QMessageBox.warning(
                self,
                "Cannot load map layer",
                str(error)
            )
            return
        except QgsCsException as error:
            QMessageBox.warning(
                self,
                "Cannot load map layer",
                f"Could not transform the layer coordinates to latitude and longitude: {error}"
            )
            return

        if not data_rows:
            QMessageBox.warning(
                self,
                "Cannot load map layer",
                "The selected layer contains no point geometries to import."
            )
            return

        table = self.data_attribute_table
        table.clearContents()
        table.setColumnCount(len(selected_headers))
        table.setRowCount(len(data_rows))
        table.setHorizontalHeaderLabels(selected_headers)
        for row_index, row_values in enumerate(data_rows):
            for column_index, value in enumerate(row_values):
                table.setItem(row_index, column_index, QTableWidgetItem(value))

        if skipped_feature_count:
            QMessageBox.warning(
                self,
                "Some map layer features were skipped",
                f"Imported selected fields, but skipped {skipped_feature_count} feature(s) with empty geometries."
            )

    def format_map_layer_value(self, header, value):
        field_start, field_end = seg_header_specs[
            self.map_layer_type_dropdown.currentText()
        ][header]
        field_width = field_end - field_start + 1

        if isinstance(value, (int, float)) and not isinstance(value, bool):
            value_text = str(value)
            if len(value_text) <= field_width and "e" not in value_text.lower():
                return value_text
            numeric_value = value
        else:
            value_text = str(value)
            if len(value_text) <= field_width:
                return value_text
            if "." not in value_text and "e" not in value_text.lower():
                raise ValueError(
                    f"{header} value exceeds its SEG field width of {field_width}."
                )
            try:
                numeric_value = float(value_text)
            except ValueError:
                raise ValueError(
                    f"{header} value exceeds its SEG field width of {field_width}."
                ) from None

        for precision in range(field_width, -1, -1):
            formatted_value = f"{numeric_value:.{precision}f}"
            if len(formatted_value) <= field_width:
                return formatted_value

        raise ValueError(f"{header} value cannot fit its SEG field width of {field_width}.")

    # define a function to autoparse the input file based on SEG specs
    def autoparse(self):
        # count the number of lines to skip from the file header
        header_lines = self.calculate_header()

        line_idx = 1

        # define a dictionary to hold the data from the table
        file_dict = {header: [] for header in seg_header_specs[self.seg_spec_dropdown.currentText()]}

        # open the original file and iterate through
        with open(self.input_file_selector_line.text(), "r") as fin:
            lines = fin.readlines()
            for line in lines:

                # skip file header content lines
                if line_idx <= header_lines:
                    line_idx += 1
                    continue

                # get the values for each of the headers for each line
                else:
                    for data_header in list(seg_header_specs[self.seg_spec_dropdown.currentText()]):
                        data_header_range = seg_header_specs[self.seg_spec_dropdown.currentText()][data_header]
                        data_header_start = data_header_range[0]
                        data_header_end = data_header_range[1]
                        data_header_val = line[data_header_start - 1:data_header_end]

                        if data_header in lat_header_possibilities or data_header in lon_header_possibilities:
                            data_header_val = self.lat_lon_naming(data_header, data_header_val)

                        file_dict[data_header].append(data_header_val)

        # loop through each header to find which are not blank. add those to the attribute table
        for key in file_dict:
            values_list = file_dict.get(key)
            
            # Returns True if all items are blank or whitespace
            are_all_blank = all(not val.strip() for val in values_list)

            # if all values are not blank, then add them to the attribute table
            if are_all_blank == False:
                self.data_attribute_table.insertColumn(self.data_attribute_table.columnCount())
                self.data_attribute_table.setHorizontalHeaderItem(self.data_attribute_table.columnCount() - 1, QTableWidgetItem(key),)
                for row_idx, value in enumerate(values_list):
                    self.data_attribute_table.setItem(row_idx, self.data_attribute_table.columnCount() - 1, QTableWidgetItem(value))

    def update_data_parser_headers(self):
        self.data_parser_headers.clear()
        self.data_parser_headers.addItems(list(seg_header_specs[self.seg_spec_dropdown.currentText()]))
    
    def parse_data(self):
        dec = False
        drop = False
        # grab the values for the indices from the text boxes above the attribute box, for the current header
        current_header = self.data_parser_headers.currentText()
        all_header_indices = self.data_parser_table.selectionModel().selectedIndexes()
        header_indices = sorted(set(index.column() for index in all_header_indices))
        
        if len(header_indices) > 0:
            start_idx = header_indices[0] + 1
            end_idx = header_indices[-1] + 1
            self.data_parser_headers_start_box.setText(str(start_idx))
            self.data_parser_headers_end_box.setText(str(end_idx))
        else:
            start_idx = int(self.data_parser_headers_start_box.text())
            end_idx = int(self.data_parser_headers_end_box.text())
        
        # determine whether there will be a decimal point to add, and where its index is
        if self.data_parser_headers_decimal_box.text():
            dec_idx = int(self.data_parser_headers_decimal_box.text())
            dec = True

        # determine whether there are indices to ignore, and where they are
        column_index = self.data_attribute_table.columnCount()

        # scan the input data file to retain just the data, dropping the file header content
        data_lines = []
        with open(self.input_file_selector_line.text(), 'r') as fin:
            input_lines = fin.readlines()
            for line in input_lines:
                if line[0] != 'H':
                    data_lines.append(line)

        # add a column to the attribute table to be populated
        self.data_attribute_table.insertColumn(column_index)

        # parse the data accordingly, and add to the table
        for data_line in range(len(data_lines)):
            raw_val = data_lines[data_line][start_idx - 1:end_idx]
            
            if (current_header == 'Latitude') and ('N' in raw_val) or ('S' in raw_val) or ('E' in raw_val) or ('W' in raw_val):
                drop = True
                drop_idx = []
                for direction in ['N', 'S', 'E', 'W']:
                    if direction in raw_val:
                        drop_idx.append(start_idx + raw_val.index(direction))
            
            # if there is no decimal and nothing to be dropped:
            val = raw_val

            # if there is a decimal point to consider, but nothing to drop:
            if dec == True and drop == False:
                val = f'{data_lines[data_line][start_idx - 1:dec_idx]}.{data_lines[data_line][dec_idx:end_idx]}'

            # if there is not a decimal point, but a value to be dropped:
            elif dec == False and drop == True:
                parts = []
                st = start_idx - 1

                for idx in drop_idx:
                    parts.append(f'{data_lines[data_line][st:idx - 1]}')
                    st = idx

                parts.append(f'{data_lines[0][idx:end_idx]}')

                val = ''.join(parts)

            # if there is both a decimal point to be added and values to be dropped:
            elif dec == True and drop == True:
                # first, add the decimal point
                val_dec = f'{data_lines[data_line][start_idx - 1:dec_idx]}.{data_lines[data_line][dec_idx:end_idx]}'

                # make a modified list of indices to drop, based on the positioning of the decimal point
                mod_idx = []
                for idx in drop_idx:
                    if idx >= dec_idx:
                        mod_idx.append((idx + 1) - start_idx)
                    else:
                        mod_idx.append((idx) - start_idx)

                list_val = list(val_dec)

                itr = 0
                for idx in mod_idx:
                    idx -= itr
                    del list_val[idx]
                    itr += 1

                val = ''.join(list_val)
            
            # handle latitude and longitude assignments
            if (current_header == 'Latitude') and ('S' in raw_val) and ('-' not in raw_val):
                val = f'-{val}'

            if (current_header == 'Longitude') and ('W' in raw_val) and ('-' not in raw_val):
                val = f'-{val}'

            self.data_attribute_table.setItem(data_line, column_index, QTableWidgetItem(val))
        self.data_attribute_table.setHorizontalHeaderItem(column_index, QTableWidgetItem(current_header))

    def remove_column(self):
        self.data_attribute_table.removeColumn(self.data_attribute_table.currentColumn())

    def add_map_layer(self):
        table = self.data_attribute_table
        project = QgsProject.instance()
        layer_crs = project.crs()
        if not layer_crs.isValid():
            QMessageBox.warning(self, "Cannot add map layer", "Set a valid project CRS before plotting positions.")
            return

        column_names = []
        for column in range(table.columnCount()):
            header = table.horizontalHeaderItem(column)
            if header is None or not header.text().strip():
                QMessageBox.warning(self, "Cannot add map layer", "Every attribute column must have a header.")
                return
            column_names.append(header.text())

        column_indices = {name: index for index, name in enumerate(column_names)}
        if {'Latitude', 'Longitude'}.issubset(column_indices):
            x_index = column_indices['Longitude']
            y_index = column_indices['Latitude']
            if self.import_type_dropdown.currentText() == "Map layer":
                selected_crs_name = self.map_layer_crs_dropdown.currentText()
                coordinate_crs = QgsCoordinateReferenceSystem(
                    self.map_layer_crs_options[selected_crs_name]
                )
            else:
                coordinate_crs = QgsCoordinateReferenceSystem("EPSG:4326")
        else:
            QMessageBox.warning(
                self,
                "Cannot add map layer",
                "The attribute table must contain Latitude and Longitude columns."
            )
            return

        layer = QgsVectorLayer("Point", "Positions", "memory")
        layer.setCrs(layer_crs)
        provider = layer.dataProvider()
        provider.addAttributes([QgsField(name, QMetaType.Type.QString) for name in column_names])
        layer.updateFields()
        coordinate_transform = QgsCoordinateTransform(coordinate_crs, layer_crs, project)

        features = []
        for row in range(table.rowCount()):
            values = []
            for column in range(table.columnCount()):
                item = table.item(row, column)
                values.append(item.text().strip() if item is not None else "")

            try:
                x = float(values[x_index])
                y = float(values[y_index])
            except ValueError:
                continue

            if coordinate_crs.authid() == "EPSG:4326" and not (-180 <= x <= 180 and -90 <= y <= 90):
                continue

            feature = QgsFeature(layer.fields())
            point = coordinate_transform.transform(QgsPointXY(x, y))
            feature.setGeometry(QgsGeometry.fromPointXY(point))
            feature.setAttributes(values)
            features.append(feature)

        if not features:
            QMessageBox.warning(self, "Cannot add map layer", "No rows contain valid coordinates.")
            return

        provider.addFeatures(features)
        layer.updateExtents()
        project.addMapLayer(layer)

    def save_new_file(self):
        fout = QFileDialog.getSaveFileName(self, "Save File", "", "Positioning files (*.sp1 *.sps *.rps);;All Files (*)")
        
        output_file_path = fout[0]
        if not output_file_path:
            return
        
        else:
            output_file_stem, _ = os.path.splitext(output_file_path)
            output_file_path_csv = f'{output_file_stem}.csv'
            
            # print it in the "output file" text edit line
            self.output_line.setText(output_file_path)
            
            # make a list to hold CSV data, that will be saved if the CSV data box is checked
            csv_data_list_all = []
            
            # first, write the header info:
            with open(output_file_path, 'w') as output_file:
                output_file.write(self.header_text.toPlainText())
                
                # determine the headers included in the attribute table:
                parsed_headers = []
                # Gather header names
                for col in range(self.data_attribute_table.columnCount()):
                    parsed_headers.append(self.data_attribute_table.horizontalHeaderItem(col).text())
                csv_data_list_all.append(parsed_headers)

                # start looping through the attribute table, row by row
                for row in range(self.data_attribute_table.rowCount()):
                    # for each row, make an empty list of exactly 80 characters, that will be joined as a string and written to the output file
                    data_list = []
                    for i in range(0,80):
                        data_list.append(' ')

                    # also, make an empty list for the CSV
                    csv_data_list = []
                    
                    # now, loop through each column and get the data
                    for parsed_header_idx in range(len(parsed_headers)):
                        parsed_header = parsed_headers[parsed_header_idx]  # get header name
                        item = self.data_attribute_table.item(row, parsed_header_idx)
                        item_value = item.text() if item is not None else ''
                        start_idx = seg_header_specs[self.seg_spec_dropdown.currentText()][parsed_header][0] - 1  # get the starting index from the SEG specs dictionary
                        end_idx = seg_header_specs[self.seg_spec_dropdown.currentText()][parsed_header][1] - 1  # get the ending index from the SEG specs dictionary
                        entry_length = (end_idx - start_idx) + 1
                        csv_data_list.append(item_value)
                        
                        # remove any added decimals, and replace any dropped WESN values
                        if '.' in item_value:
                            item_value = ''.join(item_value.split('.'))
                            
                        if parsed_header == 'Latitude':
                            if '-' in item_value:
                                item_value = f'{item_value.split("-")[-1]}S'
                            else:
                                item_value = f'{item_value}N'
                            
                            if len(item_value) > entry_length:
                                strip = item_value[:entry_length - 1]
                                dir_indicator = item_value[-1]
                                item_value = f'{strip}{dir_indicator}'

                        if parsed_header == 'Longitude':
                            if '-' in item_value:
                                item_value = f'{item_value.split("-")[-1]}W'
                            else:
                                item_value = f'{item_value}E'
                            
                            if len(item_value) > entry_length:
                                strip = item_value[:entry_length - 1]
                                dir_indicator = item_value[-1]
                                item_value = f'{strip}{dir_indicator}'
                        
                        # add the item to the list according to its indices, and length. the `Line name` is left justified, everything else is right justified                            
                        item_length = len(item_value)
                        
                        # find the index locations for the current header info
                        if item_length <= entry_length:
                            # if the header is Line name, it should be left justified
                            if parsed_header == 'Line name':
                                item_indices = list(range(start_idx, (end_idx + 1) - item_length))
                            # otherwise, right justify
                            else:
                                item_indices = list(range((end_idx + 1) - item_length, end_idx + 1))

                        else:
                            item_indices = list(range(start_idx, end_idx + 1))

                        # replace the items in the empty `data_list` with the values at the correct locations
                        for char_idx in range(item_length):
                            char = item_value[char_idx]
                            item_idx = item_indices[char_idx]
                            data_list[item_idx] = char

                    csv_data_list_all.append(csv_data_list)
                    newly_formatted_row = "".join(data_list)
                    output_file.write(f"{newly_formatted_row}\n")
  
    
            if self.csv_save_checkbox.isChecked():
                with open(output_file_path_csv, 'w') as output_file_csv:
                    writer = csv.writer(output_file_csv)
                    for csv_data_row in csv_data_list_all:
                        writer.writerow(csv_data_row)



class SeismicManager:
    def __init__(self, iface):
        self.iface = iface
        self.action = None
        self.dialog = None

    def initGui(self):
        icon = os.path.join(plugin_dir, 'icon.png')
        self.action = QAction(QIcon(icon), window_name, self.iface.mainWindow())
        self.action.triggered.connect(self.run)
        self.iface.addToolBarIcon(self.action)

    def unload(self):
        if self.action is not None:
            self.iface.removeToolBarIcon(self.action)
            self.action = None
        if self.dialog is not None:
            self.dialog.close()
            self.dialog = None

    def run(self, checked=False):
        if self.dialog is None:
            self.dialog = SeismicManagerDialog(self.iface.mainWindow(), iface=self.iface)
        self.dialog.show()
        self.dialog.raise_()
        self.dialog.activateWindow()

seg_header_specs = {
        'SEG P1': {
                'Record ID': [1, 1],
                'Line name': [2, 17],
                'Shotpoint ID': [18, 25],
                'Reshoot code': [26, 26],
                'Latitude': [27, 35],
                'Longitude': [36, 45],
                'Easting': [46, 53],
                'Northing': [54, 61],
                'Elevation': [62, 66],
                'Year': [67, 68],
                'Day of year': [69, 71],
                'Hours': [72, 73],
                'Minutes': [74, 75],
                'Seconds': [76, 77]
        },
        'SEG SPS': {
                'Record ID': [1, 1],
                'Line name': [2, 17],
                'Point number': [18, 25],
                'Point index': [26, 26],
                'Point code': [27, 28],
                'Static correction': [29, 32],
                'Point depth': [33, 36],
                'Seismic datum': [37, 40],
                'Uphole time': [41, 42],
                'Water depth': [43, 46],
                'Map grid easting': [47, 55],
                'Map grid northing': [56, 65],
                'Surface elevation': [66, 71],
                'Day of year': [72, 74],
                'Time (hhmmss)': [75, 80]
        }
}

possible_headers = []
for key in seg_header_specs:
    for header in seg_header_specs[key]:
        if header not in possible_headers:
            possible_headers.append(header)

lat_header_possibilities = ['Latitude', 'Lat', 'LAT', 'latitude', 'lat']
lon_header_possibilities = ['Longitude', 'Lon', 'LON', 'longitude', 'lon']

window_name = "Seismic Data Manager"