import ast
from pathlib import Path
import unittest
from unittest.mock import Mock

def definitions(*names, **environment):
    # Load actual production definitions without starting the desktop UI.
    path = Path(__file__).with_name('main.py')
    tree = ast.parse(path.read_text(encoding='utf-8'))
    selected = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
    if len(selected) != len(names):
        raise AssertionError('A production definition is missing')
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), 'exec'), environment)
    return environment

import math

class GeometryTests(unittest.TestCase):
    def setUp(self):
        self.label = Mock()
        self.env = definitions('cal_sphere', 'cal_cone', 'compute', math=math,
            show_label=self.label, Label_1=Mock(), draw_shape=Mock(),
            shapetype=['球','円錐','三角形','長方形','ひし形','直方体','三角錐','四角錐','三角柱'])
    def test_sphere(self):
        self.env['cal_sphere'](3)
        self.assertEqual(self.label.configure.call_args.kwargs['text'], '体積: 113.097 cm³')
    def test_cone(self):
        self.env['cal_cone'](2, 3)
        self.assertEqual(self.label.configure.call_args.kwargs['text'], '体積: 12.566 cm³')
    def test_triangle_and_cuboid(self):
        self.env.update(entry_v=Mock(get=Mock(return_value='4')), entry_b=Mock(get=Mock(return_value='6')),
                        entry_h=Mock(get=Mock(return_value='3')), shapes='三角形')
        self.env['compute']()
        self.assertEqual(self.label.configure.call_args.kwargs['text'], '面積: 12.000 cm²')
        self.env['shapes']='直方体'
        self.env['compute']()
        self.assertEqual(self.label.configure.call_args.kwargs['text'], '体積: 72.000 cm³')
    def test_invalid_radius(self):
        self.env.update(shapes='球', entry_v=Mock(get=Mock(return_value='-1')))
        self.env['compute']()
        self.env['Label_1'].configure.assert_called_once()
        self.label.configure.assert_not_called()
