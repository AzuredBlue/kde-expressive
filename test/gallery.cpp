// Renders common QtWidgets controls, in several states, to a PNG.
// Usage: gallery out.png    (style and colors come from the environment, see render.sh)
#include <QtWidgets>

// Forces a state that normally needs a mouse or keyboard, by painting through the style directly.
template <class Option, class Init>
static QWidget *forced(QStyle::ControlElement element, QSize size, Init init)
{
    class Painted : public QWidget
    {
    public:
        std::function<void(QPainter *, QWidget *)> paint;
        void paintEvent(QPaintEvent *) override
        {
            QPainter p(this);
            paint(&p, this);
        }
    };
    auto w = new Painted;
    w->setFixedSize(size);
    w->paint = [=](QPainter *p, QWidget *self) {
        Option o;
        o.initFrom(self);
        o.state = QStyle::State_Enabled | QStyle::State_Active;
        o.rect = self->rect();
        init(o);
        self->style()->drawControl(element, &o, p, self);
    };
    return w;
}

static QWidget *button(const QString &text, QStyle::State state)
{
    return forced<QStyleOptionButton>(QStyle::CE_PushButton, {104, 32}, [=](QStyleOptionButton &o) {
        o.text = text;
        o.state |= state;
    });
}

int main(int argc, char **argv)
{
    QApplication app(argc, argv);
    QWidget w;
    auto page = new QVBoxLayout(&w);
    page->setSpacing(12);
    page->setContentsMargins(20, 20, 20, 20);
    auto row = [&](std::initializer_list<QWidget *> items) {
        auto l = new QHBoxLayout;
        l->setSpacing(10);
        for (auto i : items)
            l->addWidget(i);
        l->addStretch();
        page->addLayout(l);
    };
    auto disabled = [](QWidget *x) {
        x->setEnabled(false);
        return x;
    };

    auto normal = new QPushButton("Button");
    auto def = new QPushButton("In dialog");
    def->setAutoDefault(true); // what every button in a QDialog looks like to the style
    auto checked = new QPushButton("Checked");
    checked->setCheckable(true);
    checked->setChecked(true);
    auto flat = new QPushButton("Flat");
    flat->setFlat(true);
    auto icon = new QPushButton(QIcon::fromTheme("document-save"), "With icon");
    auto menuButton = new QPushButton("Menu");
    menuButton->setMenu(new QMenu(menuButton));
    row({normal, def, checked, flat, icon, menuButton, disabled(new QPushButton("Disabled"))});
    row({button("Hover", QStyle::State_MouseOver | QStyle::State_Raised),
         button("Pressed", QStyle::State_Sunken | QStyle::State_MouseOver),
         button("Focus", QStyle::State_HasFocus | QStyle::State_KeyboardFocusChange | QStyle::State_Raised),
         button("On + hover", QStyle::State_On | QStyle::State_MouseOver),
         button("On + press", QStyle::State_On | QStyle::State_Sunken | QStyle::State_MouseOver),
         button("On + focus", QStyle::State_On | QStyle::State_HasFocus | QStyle::State_KeyboardFocusChange)});

    auto tool = [](const char *name, bool on, Qt::ToolButtonStyle s = Qt::ToolButtonIconOnly) {
        auto t = new QToolButton;
        t->setIcon(QIcon::fromTheme(name));
        t->setText("Tool");
        t->setToolButtonStyle(s);
        t->setAutoRaise(true);
        t->setCheckable(on);
        t->setChecked(on);
        return t;
    };
    row({tool("edit-copy", false), tool("format-text-bold", true), tool("edit-paste", false, Qt::ToolButtonTextBesideIcon),
         tool("view-list-details", true, Qt::ToolButtonTextBesideIcon), disabled(tool("edit-cut", false))});

    auto field = new QLineEdit("Text field");
    auto hint = new QLineEdit;
    hint->setPlaceholderText("Placeholder");
    auto search = new QLineEdit;
    search->setPlaceholderText("Search…");
    search->setClearButtonEnabled(true);
    search->addAction(QIcon::fromTheme("search"), QLineEdit::LeadingPosition);
    row({field, hint, search, disabled(new QLineEdit("Disabled"))});

    auto combo = new QComboBox;
    combo->addItems({"Combo box", "Second"});
    auto edit = new QComboBox;
    edit->addItem("Editable");
    edit->setEditable(true);
    auto spin = new QSpinBox;
    spin->setValue(42);
    auto dspin = new QDoubleSpinBox;
    auto offCombo = new QComboBox;
    offCombo->addItem("Disabled");
    row({combo, edit, spin, dspin, disabled(offCombo)});

    auto check = [](const char *t, Qt::CheckState s) {
        auto c = new QCheckBox(t);
        c->setTristate(s == Qt::PartiallyChecked);
        c->setCheckState(s);
        return c;
    };
    auto radios = new QWidget;
    auto rl = new QHBoxLayout(radios);
    rl->setContentsMargins(0, 0, 0, 0);
    auto r1 = new QRadioButton("On");
    r1->setChecked(true);
    rl->addWidget(r1);
    rl->addWidget(new QRadioButton("Off"));
    row({check("Checked", Qt::Checked), check("Unchecked", Qt::Unchecked), check("Mixed", Qt::PartiallyChecked),
         disabled(check("Disabled", Qt::Checked)), radios});

    auto slider = new QSlider(Qt::Horizontal);
    slider->setValue(60);
    slider->setMinimumWidth(240);
    auto offSlider = new QSlider(Qt::Horizontal);
    offSlider->setValue(40);
    auto bar = new QProgressBar;
    bar->setValue(60);
    bar->setMinimumWidth(240);
    auto bare = new QProgressBar;
    bare->setValue(35);
    bare->setTextVisible(false);
    row({slider, disabled(offSlider)});
    row({bar, bare});

    auto lower = new QHBoxLayout;
    lower->setSpacing(14);
    page->addLayout(lower);

    auto tabs = new QTabWidget;
    auto text = new QPlainTextEdit("Text area\nsecond line");
    for (int i = 0; i < 30; ++i)
        text->appendPlainText("line");
    text->moveCursor(QTextCursor::Start);
    tabs->addTab(text, "First");
    tabs->addTab(new QWidget, "Second");
    tabs->addTab(new QWidget, "Third");
    lower->addWidget(tabs, 2);

    auto tree = new QTreeWidget;
    tree->setHeaderLabels({"Name", "Size"});
    auto folder = new QTreeWidgetItem(tree, {"Folder", "3 items"});
    folder->setIcon(0, QIcon::fromTheme("folder"));
    for (auto n : {"One.txt", "Two.txt", "Three.txt"}) {
        auto f = new QTreeWidgetItem(folder, {n, "1 KiB"});
        f->setIcon(0, QIcon::fromTheme("text-plain"));
    }
    folder->setExpanded(true);
    folder->child(1)->setSelected(true);
    lower->addWidget(tree, 2);

    auto side = new QVBoxLayout;
    lower->addLayout(side, 1);
    auto box = new QGroupBox("Group");
    auto bl = new QVBoxLayout(box);
    bl->addWidget(new QCheckBox("Option"));
    bl->addWidget(new QLabel("Label"));
    side->addWidget(box);

    auto menu = new QMenu;
    menu->addAction(QIcon::fromTheme("document-open"), "Open")->setShortcut(QKeySequence("Ctrl+O"));
    auto hovered = menu->addAction(QIcon::fromTheme("edit-copy"), "Hovered", QKeySequence("Ctrl+H"));
    menu->addSeparator();
    auto toggle = menu->addAction("Toggle");
    toggle->setCheckable(true);
    toggle->setChecked(true);
    menu->addAction("Disabled")->setEnabled(false);
    menu->addMenu("Submenu")->addAction("x");
    menu->setActiveAction(hovered);
    menu->ensurePolished();
    menu->resize(menu->sizeHint());
    auto shot = new QLabel;
    side->addWidget(shot);
    side->addStretch();

    w.resize(960, 760);
    w.show();
    // Let deferred polishing and the style's own hover handling settle before grabbing.
    QTimer::singleShot(200, [=] { menu->popup(QPoint(0, 0)); }); // Union applies disabled colors on opening
    QTimer::singleShot(400, [&] {
        shot->setPixmap(menu->grab());
        menu->hide();
        QTimer::singleShot(200, [&] {
            const bool ok = w.grab().save(QString::fromLocal8Bit(argc > 1 ? argv[1] : "gallery.png"));
            app.exit(ok ? 0 : 1);
        });
    });
    return app.exec();
}
