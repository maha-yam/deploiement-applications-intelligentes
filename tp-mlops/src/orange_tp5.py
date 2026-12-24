"""TP5 etapes 4-6 : ouvre le workflow Orange dans l'application reelle, sans clic,
import faulthandler; faulthandler.dump_traceback_later(95, exit=True)
releve Test and Score avant/apres amelioration, enregistre captures et modele."""
import sys, os, time, tempfile, shutil
R = 'C:/Users/Administrateur/tp-mlops/'; CAP = R + 'reports/captures/'; os.makedirs(CAP, exist_ok=True); os.makedirs(R+'workflows', exist_ok=True); os.makedirs(R+'models', exist_ok=True)
# reglages isoles : la configuration Orange de l'utilisateur n'est pas touchee
from AnyQt.QtWidgets import QApplication
from AnyQt.QtCore import Qt
app = QApplication(sys.argv)
from orangewidget.settings import SettingsHandler
from Orange.canvas import config as oc
from orangecanvas import config
cfg = oc.Config(); cfg.init(); config.set_default(cfg)
from orangewidget.workflow.widgetsscheme import WidgetsScheme
from orangecanvas.registry import WidgetRegistry
from orangecanvas.registry.qt import QtWidgetRegistry
from orangecanvas.scheme.readwrite import scheme_load, scheme_to_ows_stream
reg = QtWidgetRegistry(); d = cfg.widget_discovery(reg); d.run(cfg.widgets_entry_points())
sch = WidgetsScheme(); errs = []
scheme_load(sch, open(sys.argv[1], 'rb'), registry=reg, error_handler=errs.append)
print('erreurs de chargement :', errs)
W = {n.title: sch.widget_for_node(n) for n in sch.nodes}
def attendre(s):
    t = time.time()
    while time.time() - t < s: app.processEvents(); time.sleep(.01)
attendre(6)
def cap(titre, nom, w=0, h=0):
    x = W[titre]; x.setAttribute(Qt.WA_DontShowOnScreen, True); x.show()
    if w: x.resize(w, h)
    attendre(1)
    from AnyQt.QtWidgets import QWidget
    [q.hide() for q in x.findChildren(QWidget) if 'Notification' in type(q).__name__]
    attendre(.3); x.grab().save(CAP + nom + '.png'); x.hide()

from AnyQt.QtGui import QImage, QPainter, QColor
from AnyQt.QtCore import QRectF
f = W['File']; f.add_path(R + 'data/transactions.csv'); f.load_data(); attendre(2)
from Orange.widgets.utils.domaineditor import Column, Place
M = f.domain_editor.model(); M.setData(M.index([v[0] for v in M.variables].index('fraude'), Column.place), 'target', Qt.EditRole); f.apply_domain_edit(); attendre(3)
print('fichier :', f.last_path(), '|', len(f.data), 'lignes | cible', f.data.domain.class_vars, '| variables', f.data.domain.attributes)
ts, rf, sp = W['Test and Score'], W['Random Forest'], W['Data Sampler']
print('echantillon : %d %% stratifie=%s replicable=%s' % (sp.sampleSizePercentage, sp.stratify, sp.use_seed))
lien = next(l for l in sch.links if l.source_node.title == 'Preprocess')
def scores(t):
    fin = time.time() + 90
    while time.time() < fin:
        attendre(2)
        if len(ts.learners) == 5 and all(s.results is not None and s.stats is not None for s in ts.learners.values()): break
    ts.class_selection = '1'; ts._on_target_class_changed(); attendre(1)
    m = ts.score_table.model; H = [m.headerData(c, Qt.Horizontal) for c in range(m.columnCount())]
    I = [H.index(x) for x in ('AUC', 'CA', 'F1', 'Prec', 'Recall')]
    print('\n' + t + ' (cible = ' + ts.class_selection + ', Test on test data)\n%-20s' % 'Model' + ''.join('%8s' % H[i] for i in I))
    for r in range(m.rowCount()): print('%-20s' % m.data(m.index(r, 0)) + ''.join('%8.3f' % m.data(m.index(r, i)) for i in I))
a, ca, b_, cb = lien.source_node, lien.source_channel, lien.sink_node, lien.sink_channel; sch.remove_link(lien); attendre(2); rf.controls.n_estimators.setValue(10); rf.controls.use_random_state.setChecked(True); rf.apply()
scores('ETAPE 5 : reglages par defaut'); cap('Test and Score', 'orange_test_avant', 1000, 900)
sch.new_link(a, ca, b_, cb); rf.controls.n_estimators.setValue(100); rf.apply(); attendre(3)
scores('ETAPE 6 : kNN normalise, foret de 100 arbres'); cap('Test and Score', 'orange_test_apres', 1000, 900)
cm = W['Confusion Matrix']; k = [str(x) for x in cm.learners].index('Gradient Boosting'); cm.selected_learner[:] = [k]; cm._learner_changed(); attendre(1)
res = cm.results; import numpy as np
print('\nMatrice de confusion Gradient Boosting [[VN FP][FN VP]] :', np.array([[int(((res.actual == a) & (res.predicted[k] == b)).sum()) for b in (0, 1)] for a in (0, 1)]).tolist())
cap('Confusion Matrix', 'orange_confusion', 760, 420); cap('File', 'orange_file', 640, 860); cap('Preprocess', 'orange_preprocess', 760, 420)
sm = W['Save Model']; sm.filename = R + 'models/fraude-gb.pkcls'; sm.do_save(); print('modele :', os.path.getsize(R + 'models/fraude-gb.pkcls') // 1024, 'Ko')
sch.sync_node_properties(); sch.title = 'TP5 - Detection de fraude'
with open(R + 'workflows/fraude-tp5.ows', 'wb') as g: sch.save_to(g, pretty=True, pickle_fallback=True)
from orangecanvas.canvas.scene import CanvasScene
sc = CanvasScene(); sc.set_registry(reg); sc.set_scheme(sch); attendre(1); r = sc.itemsBoundingRect().adjusted(-20, -20, 20, 20)
im = QImage(int(r.width()), int(r.height()), QImage.Format_RGB32); im.fill(QColor('white')); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); sc.render(p, QRectF(im.rect()), r); p.end(); im.save(CAP + 'orange_workflow.png')
sys.stdout.flush(); os._exit(0)
