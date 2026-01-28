"""
Main application window.

Provides the primary UI shell with navigation and content areas.
"""

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QStackedWidget,
    QListWidget,
    QListWidgetItem,
    QStatusBar,
    QLabel,
    QMessageBox,
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QCloseEvent

from src.config.settings import get_settings
from src.core.logging import get_logger

logger = get_logger(__name__)


class MainWindow(QMainWindow):
    """
    Main application window.

    Provides navigation sidebar and stacked content area.
    """

    def __init__(self):
        super().__init__()
        self.settings = get_settings()
        self._setup_window()
        self._setup_ui()
        self._setup_statusbar()
        logger.info("Main window initialized")

    def _setup_window(self):
        """Configure window properties."""
        self.setWindowTitle(f"{self.settings.app_name} v{self.settings.app_version}")
        self.setMinimumSize(1200, 800)

        # Center window on screen
        screen = self.screen().availableGeometry()
        self.setGeometry(
            (screen.width() - 1200) // 2,
            (screen.height() - 800) // 2,
            1200,
            800,
        )

    def _setup_ui(self):
        """Initialize UI components."""
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)

        # Main layout
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Navigation sidebar
        self.nav_list = QListWidget()
        self.nav_list.setFixedWidth(200)
        self.nav_list.setIconSize(QSize(24, 24))
        self._setup_navigation()
        self.nav_list.currentRowChanged.connect(self._on_nav_changed)

        # Content area
        self.content_stack = QStackedWidget()
        self._setup_content_pages()

        # Add to layout
        layout.addWidget(self.nav_list)
        layout.addWidget(self.content_stack, 1)

        # Select first item
        self.nav_list.setCurrentRow(0)

    def _setup_navigation(self):
        """Setup navigation items."""
        nav_items = [
            ("Dashboard", "Home screen with verification status overview"),
            ("Batch Verification", "Verify multiple patients at once"),
            ("Patient Lookup", "Search and verify individual patients"),
            ("Payer Settings", "Configure payer portals and credentials"),
            ("Reports", "Generate verification reports"),
            ("Settings", "Application settings"),
        ]

        for name, tooltip in nav_items:
            item = QListWidgetItem(name)
            item.setToolTip(tooltip)
            item.setSizeHint(QSize(200, 48))
            self.nav_list.addItem(item)

    def _setup_content_pages(self):
        """Setup content pages for each navigation item."""
        # Placeholder pages - will be replaced with actual widgets
        pages = [
            self._create_placeholder_page("Dashboard", "Verification status overview"),
            self._create_placeholder_page("Batch Verification", "Import patient list and run verifications"),
            self._create_placeholder_page("Patient Lookup", "Search for individual patients"),
            self._create_placeholder_page("Payer Settings", "Configure payer portals"),
            self._create_placeholder_page("Reports", "Generate and export reports"),
            self._create_placeholder_page("Settings", "Configure application settings"),
        ]

        for page in pages:
            self.content_stack.addWidget(page)

    def _create_placeholder_page(self, title: str, description: str) -> QWidget:
        """Create a placeholder page widget."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 24px; font-weight: bold;")

        desc_label = QLabel(description)
        desc_label.setStyleSheet("font-size: 14px; color: #666;")

        coming_soon = QLabel("Coming Soon")
        coming_soon.setStyleSheet("font-size: 12px; color: #999; margin-top: 20px;")

        layout.addWidget(title_label)
        layout.addWidget(desc_label)
        layout.addWidget(coming_soon)

        return page

    def _setup_statusbar(self):
        """Setup status bar."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        # Status label
        self.status_label = QLabel("Ready")
        self.status_bar.addWidget(self.status_label)

        # Spacer
        self.status_bar.addPermanentWidget(QLabel(""))

        # Version label
        version_label = QLabel(f"v{self.settings.app_version}")
        version_label.setStyleSheet("color: #666;")
        self.status_bar.addPermanentWidget(version_label)

    def _on_nav_changed(self, index: int):
        """Handle navigation selection change."""
        self.content_stack.setCurrentIndex(index)
        item = self.nav_list.item(index)
        if item:
            logger.debug("Navigation changed", page=item.text())

    def set_status(self, message: str, timeout: int = 0):
        """
        Update status bar message.

        Args:
            message: Status message to display.
            timeout: Time in ms to show message (0 = permanent).
        """
        if timeout > 0:
            self.status_bar.showMessage(message, timeout)
        else:
            self.status_label.setText(message)

    def closeEvent(self, event: QCloseEvent):
        """Handle window close event."""
        # Confirm exit if there are pending operations
        # For now, just log and close
        logger.info("Application closing")
        event.accept()
