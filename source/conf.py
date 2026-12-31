# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

project = 'ImCoder Lab'
copyright = '2026, ImCoder Lab'
author = 'ImCoder Lab'
release = 'V1.0'

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = ['myst_parser', 'sphinx_rtd_theme']

templates_path = ['_templates']
exclude_patterns = []

language = 'zh_CN'

# 支持 markdown 文件
source_suffix = {
    '.rst': 'restructuredtext',
    '.md': 'markdown',
}

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'sphinx_rtd_theme'
html_static_path = ['_static']

# 侧栏与移动端导航
html_theme_options = {
    'logo_only': True,
    'style_nav_header_background': '#101216',
    'collapse_navigation': False,
    'navigation_depth': 4,
}
html_logo = '_static/images/imcoder-lab.svg'
html_favicon = '_static/images/imcoder.svg'

# 加载自定义 CSS
html_css_files = [
    'custom.css',
]
