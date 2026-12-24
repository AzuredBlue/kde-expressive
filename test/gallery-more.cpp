// Controls the main gallery leaves out: dialogs, open pop-ups, tables, vertical and docked parts.
// Usage: gallery-more out.png
#include <QtWidgets>

int main(int argc, char **argv)
{
    QApplication app(argc, argv);
    QMainWindow w;
    auto file = w.menuBar()->addMenu("File");
    file->addAction("Open");
    w.menuBar()->addMenu("Edit");
    auto bar = w.addToolBar("Main");
    bar->addAction(QIcon::fromTheme("document-new"), "New");
    bar->addSeparator();
    auto menuTool = new QToolButton;
    menuTool->setIcon(QIcon::fromTheme("document-open"));
    menuTool->setMenu(new QMenu(menuTool));
    menuTool->setPopupMode(QToolButton::MenuButtonPopup);
    bar->addWidget(menuTool);
    w.statusBar()->showMessage("Status bar");
    auto dock = new QDockWidget("Dock");
    auto toolbox = new QToolBox;
    toolbox->addItem(new QLabel("Page"), "Section one");
    toolbox->addItem(new QLabel("Page"), "Section two");
    dock->setWidget(toolbox);
    w.addDockWidget(Qt::LeftDockWidgetArea, dock);

    auto center = new QWidget;
    auto grid = new QGridLayout(center);
    w.setCentralWidget(center);

    auto table = new QTableWidget(4, 3);
    table->setHorizontalHeaderLabels({"Name", "Type", "Size"});
    table->setAlternatingRowColors(true);
    for (int r = 0; r < 4; ++r)
        for (int c = 0; c < 3; ++c)
            table->setItem(r, c, new QTableWidgetItem(QString("Cell %1").arg(r * 3 + c)));
    table->selectRow(1);
    grid->addWidget(table, 0, 0, 1, 2);

    auto verticals = new QWidget;
    auto vl = new QHBoxLayout(verticals);
    auto slider = new QSlider(Qt::Vertical);
    slider->setValue(60);
    slider->setTickPosition(QSlider::TicksBothSides);
    auto progress = new QProgressBar;
    progress->setOrientation(Qt::Vertical);
    progress->setValue(60);
    auto dial = new QDial;
    dial->setValue(30);
    vl->addWidget(slider);
    vl->addWidget(progress);
    vl->addWidget(dial);
    grid->addWidget(verticals, 0, 2);

    auto side = new QTabWidget;
    side->setTabPosition(QTabWidget::West);
    side->addTab(new QLabel("Side tabs"), "One");
    side->addTab(new QWidget, "Two");
    grid->addWidget(side, 1, 0);
    grid->addWidget(new QCalendarWidget, 1, 1);
    auto buttons = new QDialogButtonBox(QDialogButtonBox::Ok | QDialogButtonBox::Cancel | QDialogButtonBox::Help);
    auto column = new QVBoxLayout;
    auto busy = new QProgressBar;
    busy->setRange(0, 0);
    auto ticks = new QSlider(Qt::Horizontal);
    ticks->setTickPosition(QSlider::TicksBelow);
    ticks->setValue(40);
    auto date = new QDateTimeEdit(QDateTime(QDate(2026, 1, 2), QTime(3, 4)));
    date->setCalendarPopup(true);
    auto link = new QCommandLinkButton("Command link", "With a description");
    auto pw = new QLineEdit("read only");
    pw->setReadOnly(true);
    auto key = new QKeySequenceEdit(QKeySequence("Ctrl+S"));
    for (QWidget *x : std::initializer_list<QWidget *>{busy, ticks, date, link, pw, key, buttons})
        column->addWidget(x);
    grid->addLayout(column, 1, 2);

    w.resize(1080, 760);
    w.show();

    // Pop-ups are separate windows, so grab them and paste them into the picture.
    auto combo = new QComboBox;
    for (auto t : {"First choice", "Second choice", "Third choice"})
        combo->addItem(t);
    combo->setCurrentIndex(1);
    combo->resize(180, 32);
    combo->show();
    QTimer::singleShot(400, [&] {
        combo->showPopup();
        QTimer::singleShot(400, [&] {
            QPixmap popup = combo->view()->window()->grab();
            combo->hidePopup();
            QMessageBox box(QMessageBox::Warning, "Title", "Delete this file?", QMessageBox::Yes | QMessageBox::No);
            box.setInformativeText("This cannot be undone.");
            box.show();
            QPixmap message = box.grab();
            QPixmap all(w.width() + 380, w.height());
            all.fill(Qt::gray);
            QPainter p(&all);
            p.drawPixmap(0, 0, w.grab());
            p.drawPixmap(w.width() + 20, 20, popup);
            p.drawPixmap(w.width() + 20, 200, message);
            p.end();
            app.exit(all.save(QString::fromLocal8Bit(argv[1])) ? 0 : 1);
        });
    });
    return app.exec();
}
