"""
MkDocs hooks for variable substitution.

This hooks file processes markdown content before MkDocs renders it,
replacing variable references like ${{env.VARIABLE}} with values from mkdocs.yml.

This file is automatically copied to repositories during the build process.
"""

import fnmatch
import importlib.util
import logging
import re
import xml.etree.ElementTree as _ElementTree
import yaml
import os


# ---------------------------------------------------------------------------
# `env_add_from:` support, loaded from the SERVICE, never from the repo.
#
# This file is copied into a cloned repository as hooks.py, and mkdocs puts
# that folder on sys.path to import it. A plain `import doc_env` there would
# be an import out of attacker-controlled content: any repo could commit its
# own doc_env.py and have it executed by the build. So the module is loaded
# by absolute path from the service's own scripts/ folder - named by
# MARKDOWN_SERVICE_DIR, which app.py sets and the mkdocs subprocess inherits,
# and which a repository cannot set.
#
# Running from the service itself (still called mkdocs_hooks.py, as the tests
# and the in-process build do), this file's own folder IS the service.
# Anywhere else, no env var means no env_add_from rather than a guess.
# ---------------------------------------------------------------------------
def _load_resolve_env_from():
    service_dir = os.environ.get('MARKDOWN_SERVICE_DIR')
    if not service_dir and os.path.basename(__file__).startswith('mkdocs_hooks'):
        service_dir = os.path.dirname(os.path.abspath(__file__))
    if not service_dir:
        print("\u26a0 MARKDOWN_SERVICE_DIR not set - `env_add_from:` ignored")
        return None
    path = os.path.join(service_dir, 'scripts', 'doc_env.py')
    if not os.path.isfile(path):
        print(f"\u26a0 {path} not found - `env_add_from:` ignored")
        return None
    spec = importlib.util.spec_from_file_location('_mdsvc_doc_env', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.resolve_env_from


_resolve_env_from = _load_resolve_env_from()


def resolve_env_from(*args, **kwargs):
    """None when env_add_from is absent or unavailable; see scripts/doc_env.py."""
    if _resolve_env_from is None:
        return None
    return _resolve_env_from(*args, **kwargs)


# ---------------------------------------------------------------------------
# `env:` and `ignorefiles:` are OUR extensions to mkdocs.yml - the variable
# table and the list of module folders. MkDocs has no such settings, so its
# config validation says so, once per build, per key:
#
#     WARNING - Config value 'env': Unrecognised configuration name: env
#     WARNING - Config value 'ignorefiles': Unrecognised configuration name: …
#
# To a writer reading the build log that reads like two faults in their
# document. Both keys are deliberate, both are read (load_env_variables,
# _ignore_patterns), and neither can be renamed without breaking every repo.
#
# The warnings are collected during validation and logged afterwards, and a
# hook module is imported in between - measured on mkdocs 1.6.1: the hook's
# own import line prints BEFORE either warning. So we can drop exactly those
# two records on the way out.
#
# Exactly those: any OTHER unrecognised key still warns, because that one is
# probably a typo and the author needs to see it.
# ---------------------------------------------------------------------------
_OUR_CONFIG_KEYS = ('env', 'ignorefiles', 'ignore_files')
_SILENCED = {f"Config value '{k}': Unrecognised configuration name: {k}"
             for k in _OUR_CONFIG_KEYS}


class _KnownKeyFilter(logging.Filter):
    """Drop the 'unrecognised' warning for the keys this pipeline defines."""

    def filter(self, record):
        return record.getMessage() not in _SILENCED


def _silence_our_config_warnings():
    """Attach the filter once, at import time (validation is still running)."""
    log = logging.getLogger('mkdocs.config')
    if not any(isinstance(f, _KnownKeyFilter) for f in log.filters):
        log.addFilter(_KnownKeyFilter())


_silence_our_config_warnings()


# ---------------------------------------------------------------------------
# md_in_html fix: authors write tables/images inside a bare block-HTML wrapper:
#
#     <center>
#
#     | col | col |
#     | --- | --- |
#     | a   | b   |
#
#     </center>
#
# MkDocs' `md_in_html` only parses markdown inside an HTML block when the
# opening tag carries `markdown="1"`. Without it the table/image renders as
# LITERAL pipe text (the "broken tables" symptom). We auto-add `markdown="1"`
# at build time so the DOCUMENTATION DOES NOT HAVE TO CHANGE.
# ---------------------------------------------------------------------------
_MD_WRAP_TAGS = r'center|div|section|figure|figcaption|aside'
# A bare block wrapper (no `markdown` attr) whose opening tag is followed by a
# BLANK LINE and then real content = an author using it as a markdown container
# (tables, images, bold, content tabs `=== "…"`, lists, headings, …). The blank
# line is the tell that markdown — not raw inline HTML — follows. We don't try to
# enumerate the first token (bold `**`, tabs `===`, tables `|`, etc.); any
# non-empty, non-immediately-closing content qualifies.
_BARE_WRAP_RE = re.compile(
    r'(<(?:' + _MD_WRAP_TAGS + r')\b)((?![^>]*\bmarkdown\b)[^>]*)(>)'
    r'(\s*\n\s*\n)'          # opening tag then a blank line -> block content
    r'(?=\s*(?!</)\S)',      # …and there IS content (not immediately closed)
    re.IGNORECASE,
)


def fix_md_in_html_wrappers(markdown_text):
    """Add `markdown="1"` to bare block-HTML wrappers that contain markdown, so
    tables/images/content-tabs inside e.g. `<center>` render under md_in_html."""
    return _BARE_WRAP_RE.sub(
        lambda m: f'{m.group(1)}{m.group(2)} markdown="1"'
                  f'{m.group(3)}{m.group(4)}',
        markdown_text,
    )


def load_env_variables(config):
    """Load environment variables from mkdocs.yml config.

    Returns:
        dict: Environment variables from the 'env' section
    """
    # Try to get env from config.extra
    if hasattr(config, 'extra') and isinstance(config.extra, dict):
        env_vars = config.extra.get('env', {})
        if env_vars:
            return env_vars

    # Fallback: Load directly from mkdocs.yml file
    try:
        config_file = config.config_file_path
        with open(config_file, 'r', encoding='utf-8') as f:
            yaml_content = f.read()

        # Custom YAML loader that handles Python tags without importing
        class FlexibleLoader(yaml.SafeLoader):
            pass

        def python_name_constructor(loader, suffix, node):
            # Return placeholder for Python name tags
            return f"<python:{suffix}>"

        FlexibleLoader.add_multi_constructor(
            'tag:yaml.org,2002:python/name:',
            python_name_constructor
        )

        data = yaml.load(yaml_content, Loader=FlexibleLoader)

        if not data or 'env' not in data:
            return {}

        env_vars = data['env']

        # Post-process to preserve numeric strings (e.g., "2025.10" that became 2025.1)
        for key, value in list(env_vars.items()):
            if isinstance(value, float):
                # Try to find the original value in the YAML text
                pattern = rf'^[ \t]*{re.escape(key)}:[ \t]+(\d+\.\d+)[ \t]*(?:#.*)?$'
                match = re.search(pattern, yaml_content, re.MULTILINE)
                if match:
                    original_value = match.group(1)
                    # Replace float with string if precision was lost
                    if original_value != str(value):
                        env_vars[key] = original_value

        return env_vars

    except Exception as e:
        print(f"⚠ Warning: Could not load env variables from mkdocs.yml: {e}")
        return {}


def sidecar_config(page_path):
    """The parsed `config.yml`/`config.yaml` beside the page, or {}.

    realpath, not abspath: the symlink plugin publishes a page a second time
    under another folder - virtualization/hypervisors/xen/… - and that folder
    has no config.yml, so the copy rendered every ${{env.DEVKIT_*}} as literal
    text and its links warned. Following the link finds the sidecar the
    original sits next to.
    """
    try:
        base_dir = os.path.dirname(os.path.realpath(page_path))
    except (TypeError, ValueError, OSError):
        return {}
    for name in ('config.yml', 'config.yaml'):
        sidecar = os.path.join(base_dir, name)
        if not os.path.isfile(sidecar):
            continue
        try:
            with open(sidecar, 'r', encoding='utf-8') as fh:
                content = fh.read()
            # As MarkdownProcessor.parse_yaml_file does: a python tag would
            # make safe_load raise, and a sidecar is not worth a build for.
            content = re.sub(r'!!python/\S+', '""', content)
            cfg = yaml.safe_load(content) or {}
        except (OSError, yaml.YAMLError) as exc:
            print(f"\u26a0 Could not read {name} beside {os.path.basename(page_path)}: {exc}")
            return {}
        return cfg if isinstance(cfg, dict) else {}
    return {}


def page_env_variables(config, page_path):
    """The ${{env.X}} map for ONE page.

    mkdocs.yml `env:`, the page's sidecar on top, and on top of that every
    file the sidecar's `env_add_from:` pulls in. See doc_env.py.
    """
    env = dict(load_env_variables(config) or {})
    repo_env = dict(env)        # mkdocs.yml alone, for the env_add_from paths
    if not page_path:
        return env
    cfg = sidecar_config(page_path)
    sidecar = cfg.get('env')
    if isinstance(sidecar, dict):
        env.update(sidecar)
    try:
        root = os.path.dirname(os.path.abspath(config['config_file_path']))
    except (KeyError, TypeError, AttributeError):
        root = None
    pulled = resolve_env_from(cfg, os.path.dirname(os.path.realpath(page_path)),
                              env, roots=[root] if root else [],
                              global_env=repo_env)
    return env if pulled is None else pulled


def sidecar_env_variables(page_path):
    """`env:` from a `config.yml`/`config.yaml` sitting beside the page.

    A page declares its own global variables in a sidecar instead of adding
    them to the repo-wide `env:`:

        docs/.../premium-065a/gsrd/config.yml     PDK_DEVKIT_ID: a5e065ab32aea
        docs/.../premium-065b/gsrd/config.yml     PDK_DEVKIT_ID: a5e065bb32ae6

    which is what lets two variants share one 1500-line module through
    `<!-- include -->` instead of keeping two copies of it.

    MarkdownProcessor.merge_sidecar_env and app._load_ft_env_vars have read
    this for a while; the mkdocs build never did, so every `${{env.PDK_*}}`
    reached the page as literal text. Same two names, same directory only (no
    walking up), same precedence: the sidecar wins over mkdocs.yml.
    """
    try:
        # realpath, not abspath: the symlink plugin publishes a page a second
        # time under another folder - virtualization/hypervisors/xen/… - and
        # that folder has no config.yml, so the copy rendered every
        # ${{env.DEVKIT_*}} as literal text and its links warned. Following
        # the link finds the sidecar the original sits next to.
        base_dir = os.path.dirname(os.path.realpath(page_path))
    except (TypeError, ValueError, OSError):
        return {}
    for name in ('config.yml', 'config.yaml'):
        sidecar = os.path.join(base_dir, name)
        if not os.path.isfile(sidecar):
            continue
        try:
            with open(sidecar, 'r', encoding='utf-8') as fh:
                content = fh.read()
            # As MarkdownProcessor.parse_yaml_file does: a python tag would
            # make safe_load raise, and a sidecar is not worth a build for.
            content = re.sub(r'!!python/\S+', '""', content)
            cfg = yaml.safe_load(content) or {}
        except (OSError, yaml.YAMLError) as exc:
            print(f"⚠ Could not read {name} beside {os.path.basename(page_path)}: {exc}")
            return {}
        env = cfg.get('env') if isinstance(cfg, dict) else None
        return env if isinstance(env, dict) else {}
    return {}


def replace_variables(markdown_text, env_vars):
    """Replace variable references in markdown text with actual values.

    Supports both ${env.VAR} and ${{env.VAR}} syntax, with optional spaces.

    Args:
        markdown_text: The markdown content to process
        env_vars: Dictionary of environment variables

    Returns:
        str: Markdown with variables replaced
    """
    if not env_vars:
        return markdown_text

    # Find all variable references: ${env.VAR} or ${{env.VAR}} or ${{ env.VAR }}
    variables = re.findall(r'\$({{? *env\.(.*?) *}}?)', markdown_text, re.IGNORECASE)

    if not variables:
        return markdown_text

    # Create uppercase mapping for case-insensitive lookup
    env_vars_upper = {k.upper(): v for k, v in env_vars.items()}

    for match in variables:
        variable = match[1]  # The variable name
        key = variable.replace(" ", "").upper()

        if key in env_vars_upper:
            value = str(env_vars_upper[key])
            # Create pattern to match this specific variable (case-insensitive)
            pattern = r"\$({{? *env\." + re.escape(variable) + r" *}}?)"
            markdown_text = re.sub(pattern, value, markdown_text, flags=re.IGNORECASE)

    return markdown_text


# ---------------------------------------------------------------------------
# Page-local variables. A page declares its own values in a block:
#
#     --- variables -- start --
#     PROJECT_REPO: altera-fpga/hsb
#     --- variables -- end --
#
# and refers to them as ${{env_local.PROJECT_REPO}}. Until now only the
# `env.` namespace was substituted at build time, so every `env_local`
# reference reached MkDocs as literal text. When one of them sits inside a
# link target, MkDocs tries to resolve that text as a path and reports the
# page as containing a broken link.
#
# This duplicates MarkdownProcessor.resolve_local_variables rather than
# importing it: app.py copies THIS FILE ALONE into the content repository as
# hooks.py, where markdown-service is not on sys.path. Keep the two in step.
# ---------------------------------------------------------------------------
_LOCAL_VAR_BLOCK_RE = re.compile(
    r'--- variables -- start --(.*?)--- variables -- end --', re.DOTALL)


def replace_local_variables(markdown_text):
    """Replace ${{env_local.VAR}} using the page's own variables block.

    The block itself is removed, as the other engine removes it, so the
    declaration does not render as content.

    Args:
        markdown_text: The markdown content of one page

    Returns:
        str: Markdown with page-local variables resolved
    """
    match = _LOCAL_VAR_BLOCK_RE.search(markdown_text)
    if not match:
        return markdown_text

    try:
        local_env = yaml.safe_load(match.group(1).strip())
    except yaml.YAMLError:
        local_env = None
    if not isinstance(local_env, dict):
        local_env = {}

    markdown_text = _LOCAL_VAR_BLOCK_RE.sub('', markdown_text)

    local_upper = {str(k).upper(): v for k, v in local_env.items()}
    for _full, variable in re.findall(r'\$({{? *env_local\.(.*?) *}}?)',
                                      markdown_text, re.IGNORECASE):
        key = variable.replace(" ", "").upper()
        if key in local_upper:
            value = str(local_upper[key])
            pattern = r"\$({{? *env_local\." + re.escape(variable) + r" *}}?)"
            # A lambda, not the raw string: a value containing a backslash
            # escape (a Windows path, a regex) must not be re-interpreted as a
            # replacement template.
            markdown_text = re.sub(pattern, lambda _m: value, markdown_text,
                                   flags=re.IGNORECASE)

    return markdown_text


# ---------------------------------------------------------------------------
# The metadata block, as a variable namespace. Fluid Topics reads this block
# for title, version, family and the rest; `${{ env_meta.X }}` lets the page
# refer to what it already declares instead of repeating it.
#
# Duplicated from MarkdownProcessor.meta_variables for the same reason as
# everything else here: app.py copies THIS FILE ALONE into the content
# repository. Keep the two in step.
# ---------------------------------------------------------------------------
_META_BLOCK_RE = re.compile(
    r'---\s*metadata\s*--\s*start\s*--(.*?)---\s*metadata\s*--\s*end\s*--',
    re.DOTALL | re.IGNORECASE)
_META_FIELD_RE = re.compile(r'\s*([A-Za-z0-9_:.\-]+)\s*:\s*(.*?)\s*$')
_META_REF_RE = re.compile(r'\$\{\{? *env_meta\.(.*?) *\}?\}')


def _local_variables(markdown_text):
    """The page's `--- variables -- start --` values, for a condition to test.

    replace_local_variables consumes the block when it substitutes; this just
    reads it, and reads every block, because after an expansion a module's
    block is as much the page's as its own.
    """
    found = {}
    for block in _LOCAL_VAR_BLOCK_RE.findall(markdown_text or ''):
        try:
            data = yaml.safe_load(block.strip())
        except yaml.YAMLError:
            continue
        if isinstance(data, dict):
            for key, value in data.items():
                found.setdefault(str(key), value)
    return found


def meta_variables(markdown_text):
    """The fields of the page's `--- metadata -- start --` block."""
    found = {}
    block = _META_BLOCK_RE.search(markdown_text or '')
    if block:
        for line in block.group(1).splitlines():
            pair = _META_FIELD_RE.match(line)
            if pair:
                found.setdefault(pair.group(1), pair.group(2))
    return found


def replace_meta_variables(markdown_text):
    """Replace `${{ env_meta.X }}` with the page's own metadata.

    The block itself is left alone - other code strips it - and an undeclared
    name stays visible, as with the other namespaces.
    """
    if 'env_meta' not in markdown_text:
        return markdown_text
    values = meta_variables(markdown_text)
    if not values:
        return markdown_text
    upper = {str(k).upper(): v for k, v in values.items()}

    def _sub(match):
        name = match.group(1).strip()
        if name in values:
            return str(values[name])
        if name.upper() in upper:
            return str(upper[name.upper()])
        return match.group(0)

    return _META_REF_RE.sub(_sub, markdown_text)


def on_page_markdown(markdown, page, config, files):
    """
    MkDocs hook that runs before markdown is converted to HTML.

    This is called for each page and allows us to modify the markdown content
    before it gets processed by MkDocs.

    Args:
        markdown: The markdown content of the page
        page: The Page object
        config: The global configuration object
        files: All files in the project

    Returns:
        str: Modified markdown content with variables replaced
    """
    # Assembly first, exactly as MarkdownProcessor orders it: a fragment's
    # ${{env.X}} and ${{env_local.X}} must be resolved in the page that pulls
    # it in, and its relative image paths are written to work from there.
    # What a `<!-- include x.md if: COND -->` may test: the repo's variables,
    # the page's own variables block, and its metadata block. Built before the
    # expansion, from the page as written.
    condition_attrs = {}
    for source in (load_env_variables(config) or {},
                   _local_variables(markdown), meta_variables(markdown)):
        for key, value in source.items():
            condition_attrs[str(key).lower()] = value

    markdown = expand_includes(
        markdown, os.path.dirname(os.path.abspath(config['config_file_path'])),
        condition_attrs)

    # Repo-wide variables from mkdocs.yml, then the page's own sidecar
    # config.yml on top of them. The sidecar is what makes a shared module
    # work: the module says ${{env.PDK_DEVKIT_ID}} and each including page
    # answers with its own value.
    page_path = getattr(getattr(page, 'file', None), 'abs_src_path', None)
    env_vars = page_env_variables(config, page_path)

    # Replace variables in the markdown
    if env_vars:
        markdown = replace_variables(markdown, env_vars)

    # Page-local variables. Unconditional: these come from the page itself, not
    # from mkdocs.yml, so a repo with no `env:` section still has them. This
    # runs before MkDocs resolves links, which is why `env.` references in link
    # targets have never warned and `env_local.` ones always did.
    markdown = replace_local_variables(markdown)

    # The third namespace: the page's own metadata block.
    markdown = replace_meta_variables(markdown)

    # Make markdown render inside bare <center>/<div>/… wrappers (tables,
    # images) without the author needing to add markdown="1".
    markdown = fix_md_in_html_wrappers(markdown)

    return markdown


# ---------------------------------------------------------------------------
# Include fragments are not pages.
#
# The modular docs style writes a fragment once and pulls it into several
# pages with `--8<-- "path"`. The image paths inside a fragment are written to
# be correct FROM THE INCLUDER, which is the only place the content is meant
# to be read. MkDocs does not know any of that: it treats every .md under
# docs_dir as a page, so it
#
#   * publishes the fragment at its own URL, where those relative paths do not
#     resolve, and
#   * reports each of them as a link to a missing target.
#
# Whether the fragment's own page looks broken is pure luck: when MkDocs
# cannot resolve a link it leaves the href verbatim, and `use_directory_urls`
# then adds one directory level. A fragment written with `../../` absorbs that
# level and renders fine; one written with `./` does not and 404s. Two
# fragments in the same repo can differ for no reason the author can see.
#
# So: a .md that another page includes is dropped from the page collection -
# whether or not the nav names it, because content that is reused is a module
# and a module has no URL of its own. ONLY the .md. Excluding the whole folder
# instead (the obvious `exclude_docs: doc_modules/`) takes the images with it
# and breaks them on the includer pages too, and MkDocs reports that at INFO
# level where a long build hides it.
#
# This lives here rather than in each repo's `exclude_docs` on purpose: it
# needs no naming convention, so it cannot miss a fragment folder someone
# named differently, and it cannot swallow a real page by over-matching a
# glob.
# ---------------------------------------------------------------------------
_SNIPPET_RE = re.compile(r'^\s*--8<--\s+"([^"\n]+)"\s*$', re.MULTILINE)

# The repos assemble modular content with OUR directive, not with snippets:
#
#     <!-- include ./docs/ed-ai-suite/doc_modules/intro.md -->
#     <!-- include PREFIX ./docs/shared/body.md -->
#     <!-- include ./docs/shared/body.md#header:Overview -->
#
# MarkdownProcessor expands these on the publish path. `mkdocs build` did not,
# so the directive survived into the built page as an HTML comment: the
# including page was missing the shared content entirely, and the fragment was
# published as an orphan page where its relative image paths - written to be
# correct from the INCLUDER - resolved against the wrong folder. That orphan is
# what every reported image warning came from.
#
# Semantics are copied from MarkdownProcessor.include_files_with_sections so
# both paths assemble a page the same way. links.md is skipped there and here.
_INCLUDE_RE = re.compile(r'<!--\s*include\s+([^>]*?)\s*-->')
_INCLUDE_EXTS = ('.md', '.mdi')
# Ten levels, matching MarkdownProcessor.MAX_INCLUDE_DEPTH: the two engines
# assemble the same repos and must agree on how deep an include may nest.
_MAX_INCLUDE_DEPTH = 10
# A depth cap alone does not bound the work: one file including another ten
# times, five deep, is 100k copies. Cap the fan-out and the assembled size too,
# and refuse a file already being expanded so a cycle stops at once.
_MAX_INCLUDES_PER_PAGE = 300
_MAX_ASSEMBLED_BYTES = 4 * 1024 * 1024


def split_include_condition(spec):
    """`path.md if: COND` -> ('path.md', 'COND'). No clause -> (spec, None).

    A conditional include is written as a trailing clause on the ordinary
    directive, so it composes with PREFIX and #section and there is no second
    directive name to learn:

        <!-- include ./docs/mod/a76.md if: XEN_HAS_A76 -->
        <!-- include PREFIX ./docs/x.md#header:Setup if: VER>=26.1 -->

    Duplicated from MarkdownProcessor.split_include_condition - app.py copies
    THIS FILE ALONE into the content repository. Keep the two in step.
    """
    m = re.search(r'\s+if:\s*(.+)$', str(spec), re.IGNORECASE)
    if not m:
        return str(spec), None
    return str(spec)[:m.start()].strip(), m.group(1).strip()


def evaluate_condition(cond, attrs):
    """Is COND true? The same language `<!-- if: COND -->` uses.

        FAMILY=Agilex 3            equals, ignoring case and spaces
        FAMILY=Agilex 3|Agilex 5   either value of one attribute
        VER>=26.1                  version-aware comparison
        A=1, B=2                   every term must hold (`,` is AND)
        A=1 and B=2                the same, spelled out
        A=1 or B=2                 either condition
        A=1, B=2 or C=3            `or` binds loosest: (A and B) or C
        XEN_HAS_A76                set to a truthy value

    Mirrors MarkdownProcessor.evaluate_condition; keep the two in step.
    """
    def _ver(value):
        nums = tuple(int(x) for x in re.findall(r'\d+', str(value)))
        return nums or (0,)

    def _norm(value):
        return str(value).strip().lower()

    def _value_of(key):
        """The attribute this key names, or the key itself.

        An author may write the bare name - `FAMILY=Agilex 3` - or the
        `${{ env.FAMILY }}` form used everywhere else. The second is
        substituted before the condition is evaluated, so by the time we
        see it the term already reads `Agilex 3=Agilex 3`: comparing the
        key as a literal is what makes that work. A key that is neither a
        known attribute nor equal to the value stays false, so a typo is
        still a typo.
        """
        key = key.strip()
        unwrapped = re.sub(r'^\$\{\{?\s*env(?:_local|_meta)?\.(.*?)\s*\}?\}$',
                           r'\1', key)
        if unwrapped.lower() in attrs:
            return attrs[unwrapped.lower()]
        if key.lower() in attrs:
            return attrs[key.lower()]
        return key

    def _term(term):
        term = term.strip()
        if not term:
            return True
        for op in ('>=', '<=', '==', '!=', '>', '<'):
            if op in term:
                key, val = term.split(op, 1)
                act = _value_of(key)
                if op in ('==', '!='):
                    eq = _norm(act) == _norm(val)
                    return eq if op == '==' else not eq
                a, b = _ver(act), _ver(val)
                return {'>=': a >= b, '<=': a <= b, '>': a > b, '<': a < b}[op]
        if '=' in term:
            key, val = term.split('=', 1)
            options = [o.strip().lower() for o in val.split('|')]
            return _norm(_value_of(key)) in options
        return _norm(_value_of(term)) in ('true', '1', 'yes', 'on')

    # `or` binds loosest, then `and` / `,`, then the terms themselves.
    # Word operators rather than more punctuation: `|` already means
    # "either value" inside one term, so `a|b` reading as OR between whole
    # conditions would be two meanings for one symbol.
    def _conjunction(part):
        terms = [t for chunk in part.split(',')
                 for t in re.split(r'\s+and\s+', chunk, flags=re.IGNORECASE)]
        return all(_term(t) for t in terms if t.strip())

    return any(_conjunction(p)
               for p in re.split(r'\s+or\s+', str(cond), flags=re.IGNORECASE))


def _parse_include(body):
    """(prefix, path, section, condition) from an include directive's body."""
    spec = body.strip()
    spec, condition = split_include_condition(spec)
    prefix = None
    m = re.match(r'^(\w+)\s+(.+)$', spec)
    if m and ('.md' in m.group(2) or '/' in m.group(2)):
        prefix, spec = m.group(1), m.group(2).strip()
    path, section = spec, None
    if '#' in spec:
        path, section = spec.split('#', 1)
    return (prefix, path.strip(), (section.strip() if section else None),
            condition)


def _extract_section(content, section):
    """The `#marker:id` / `#header:Name` slice of an included file."""
    if section.startswith('marker:'):
        section_id = section[len('marker:'):].strip()
        m = re.search(
            r'<!--\s*section start:\s*' + re.escape(section_id) + r'\s*-->'
            r'(.*?)<!--\s*section end:\s*' + re.escape(section_id) + r'\s*-->',
            content, re.DOTALL | re.IGNORECASE)
        return m.group(1).strip() if m else \
            f'<!-- Missing marker section: {section_id} -->'

    if section.startswith('header:'):
        name = section[len('header:'):].strip()
        lines = content.splitlines()
        start, level = None, 0
        head_re = re.compile(r'^(#+)\s+' + re.escape(name) + r'\s*$', re.IGNORECASE)
        for idx, line in enumerate(lines):
            m = head_re.match(line.strip())
            if m:
                start, level = idx, len(m.group(1))
                break
        if start is None:
            return f'<!-- Missing header section: {name} -->'
        end = len(lines)
        for idx in range(start + 1, len(lines)):
            m = re.match(r'^(#+)\s+', lines[idx].strip())
            if m and len(m.group(1)) <= level:
                end = idx
                break
        return '\n'.join(lines[start:end]).strip()

    return content


def _resolve_include(rel, root):
    """Absolute path of an include target, or None if it is not allowed.

    normpath + startswith is NOT enough, which is what this used to do. It
    collapses `..` lexically but does not follow symlinks, so a link committed
    inside the repo (`docs/x -> /etc`) passed the check and was then opened.
    These repos do contain symlinks and the image ships a symlink plugin, so
    that is a live shape, not a hypothetical. realpath on both sides, as
    MarkdownProcessor._safe_include_path already does.

    Two further limits, because this resolves against the REPO ROOT (the
    directives are written `./docs/...`, so it has to) and the repo root holds
    .git. A clone here carries an x-access-token in .git/config, so
    `<!-- include ./.git/config -->` would have inlined a live credential into
    a published page:

      * the target must be a .md or .mdi file. Across 595 real directives the
        split is 579 .md and 16 .mdi, and nothing else, so this costs nothing.
        .mdi matters: that is what carries the variables blocks.
      * no path component may start with a dot, which rules out .git, .env and
        friends. No real directive has one.

    Both checks run on the RESOLVED path, not on the text of the directive.
    Checking the text alone leaves a differential a symlink walks straight
    through: `docs/notes.md -> ../.git/config` is spelled `.md` with no dot
    component, and it lands inside the repo root, so a literal check passes it
    and the token is inlined anyway. The same trick aims an allowed extension
    at a file of any other type.
    """
    rel = (rel or '').strip()
    if not rel or os.path.isabs(rel):
        return None
    # Cheap reject on the text first, before touching the filesystem. Not
    # sufficient on its own, which is the point of re-checking below.
    if os.path.splitext(rel)[1].lower() not in _INCLUDE_EXTS:
        return None
    parts = rel.replace('\\', '/').split('/')
    if any(p.startswith('.') and p not in ('.', '..') for p in parts):
        return None

    base = os.path.realpath(root)
    path = os.path.realpath(os.path.join(base, rel))
    if path == base or not path.startswith(base + os.sep):
        return None
    if not os.path.isfile(path):
        return None

    # The authoritative pass: what did we actually end up pointing at?
    if os.path.splitext(path)[1].lower() not in _INCLUDE_EXTS:
        return None
    if any(p.startswith('.') and p not in ('.', '..')
           for p in os.path.relpath(path, base).split(os.sep)):
        return None
    return path


def expand_includes(markdown_text, root, _attrs=None, _depth=0,
                    _budget=None, _chain=()):
    """Inline `<!-- include ... -->` directives, fragments-within-fragments too.

    A refused directive is left visible in the page rather than dropped: a
    build that silently swallows content is worse than one that shows an
    unexpanded comment someone can see and fix.

    Args:
        markdown_text: one page's markdown
        root: the directory include paths resolve against (the repo root,
              because the directives are written as `./docs/...`)

    Returns:
        str: the assembled markdown
    """
    if _budget is None:
        _budget = {'count': 0, 'bytes': 0, 'warned': False}
    if _depth >= _MAX_INCLUDE_DEPTH or '<!-- include' not in markdown_text:
        return markdown_text

    def _over_budget():
        if not _budget['warned']:
            _budget['warned'] = True
            print("⚠ Include budget exhausted on this page; the remaining "
                  "directives are left unexpanded.")
        return True

    def _repl(m):
        body = m.group(1)
        if 'links.md' in body:          # handled separately, as on the other path
            return m.group(0)
        prefix, rel, section, condition = _parse_include(body)
        if not rel:
            return m.group(0)
        if condition is not None and not evaluate_condition(condition, _attrs or {}):
            # `<!-- include x.md if: COND -->` - the condition decides whether
            # the content arrives at all, so a false one leaves nothing behind.
            return ''
        path = _resolve_include(rel, root)
        if path is None:
            print(f"⚠ Refused include (not an allowed path): {rel}")
            return m.group(0)
        if path in _chain:
            print(f"⚠ Refused circular include: {rel}")
            return m.group(0)
        if (_budget['count'] >= _MAX_INCLUDES_PER_PAGE
                or _budget['bytes'] >= _MAX_ASSEMBLED_BYTES):
            _over_budget()
            return m.group(0)
        try:
            with open(path, 'r', encoding='utf-8') as fh:
                text = fh.read()
        except OSError:
            print(f"⚠ Include file not found: {rel}")
            return m.group(0)
        _budget['count'] += 1
        _budget['bytes'] += len(text)
        if section:
            text = _extract_section(text, section)
        if prefix:
            upper = prefix.upper()
            text = re.sub(
                r'\$\{\{? *env\.(\w+) *\}?\}',
                lambda v: '${{ env.' + upper + '_' + v.group(1).upper() + ' }}',
                text)
        # Expand what this fragment itself pulls in, carrying the chain so a
        # cycle is refused at the point it closes rather than after N rounds.
        return expand_includes(text, root, _attrs, _depth + 1, _budget,
                               _chain + (path,))

    return _INCLUDE_RE.sub(_repl, markdown_text)


# `[text](./some/page.md)` and `[text](page.md#anchor)`. Only .md targets
# matter here: this answers "does anything point at this file".
_MD_LINK_RE = re.compile(r'\]\(\s*<?([^)><\s#]+\.md)(?:#[^)>\s]*)?\s*>?\)',
                         re.IGNORECASE)


def _nav_paths(nav, found):
    """Collect every document path the nav names, at any nesting depth."""
    if isinstance(nav, str):
        found.add(nav.strip())
    elif isinstance(nav, list):
        for item in nav:
            _nav_paths(item, found)
    elif isinstance(nav, dict):
        for value in nav.values():
            _nav_paths(value, found)
    return found


def _snippet_refs(text):
    """The .md paths a page pulls in with pymdownx.snippets."""
    refs = []
    for ref in _SNIPPET_RE.findall(text):
        ref = ref.strip()
        # pymdownx allows `file.md:section`. Strip the section, but not the
        # colon in a Windows drive letter or a URL-ish path.
        head, sep, tail = ref.rpartition(':')
        if sep and head and '/' not in tail and '\\' not in tail:
            ref = head
        if ref.lower().endswith('.md'):
            refs.append(ref)
    return refs


# Patterns that describe a module in THIS documentation system, in the same
# syntax a repo writes in its own `ignorefiles:`. They are defaults, not law: a
# repo adds its own entries to mkdocs.yml and they are honoured alongside
# these, and anything the nav names or a page links to overrides a default (not
# a repo's own entry - there the author has already said what they want).
#
#   **/links.md       link reference definitions for the pages that pull them
#                     in. Written `<!-- include ./docs/.../links.md -->`, which
#                     the expander hands to the other engine, so the file is
#                     real but has no content of its own to show.
#   **/templates/**   a skeleton for writing a new document. Its placeholder
#                     image paths are not meant to resolve anywhere.
#
# If a repo disagrees with either, the answer is an entry in its mkdocs.yml,
# not a change here.
_DEFAULT_MODULE_PATTERNS = ('**/links.md', '**/templates/**')


def _match_ignore(rel_posix, patterns):
    """Does this docs-relative path match any ignore entry?

    A directory entry (`docs/doc_modules/`, what the repos write today) matches
    everything beneath it. An entry containing a wildcard is an fnmatch glob,
    so a repo can write `**/links.md` or `**/*_template.md` without us shipping
    code for it. The leading slash is what lets `**/x.md` match `x.md` at the
    top of docs/ as well as deep inside it.
    """
    for pattern in patterns:
        if '*' in pattern or '?' in pattern or '[' in pattern:
            if (fnmatch.fnmatch(rel_posix, pattern)
                    or fnmatch.fnmatch('/' + rel_posix, pattern)):
                return True
        elif rel_posix == pattern or rel_posix.startswith(pattern + '/'):
            return True
    return False


INCLUDE_MANIFEST_NAME = 'include_manifest.txt'


def _manifest_fragments(project_root, docs_dir, key):
    """Include fragments recorded before the build rewrote the tree.

    The scan in on_files looks for `<!-- include -->` in the page sources. In a
    PREVIEW build there are none left to find: MarkdownProcessor.process_folder
    expands every include and rewrites the .md files in place before mkdocs
    starts. Measured on the main preview of altera-fpga-docs - 579 directives
    in the clone, 0 in the built tree, 307 files modified - which published the
    fragments as pages and produced exactly the broken image and unresolved
    ${{env_local.X}} links this rule exists to prevent.

    So app.py writes the list first (_write_include_manifest) and we union it
    in. Absent file = nothing to add, which is correct for any caller that does
    not pre-expand, including a plain `mkdocs build`.
    """
    path = os.path.join(project_root, INCLUDE_MANIFEST_NAME)
    if not os.path.isfile(path):
        return set()
    found = set()
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as fh:
            for line in fh:
                rel = line.strip()
                if not rel or rel.startswith('#'):
                    continue
                found.add(key(os.path.join(docs_dir, rel)))
    except OSError as exc:
        print(f"⚠ Could not read {INCLUDE_MANIFEST_NAME}: {exc}")
        return set()
    if found:
        print(f"✓ {len(found)} include fragment(s) read from "
              f"{INCLUDE_MANIFEST_NAME}")
    return found


def _ignore_patterns(config):
    """The ignore entries the repo's own `ignorefiles:` key names.

    Every one of these repos declares, in its mkdocs.yml:

        ignorefiles:
          docs/doc_modules/
          docs/embedded-designs/doc_modules/

    MkDocs has no such setting - it warns `Unrecognised configuration name:
    ignorefiles` and publishes those folders as pages anyway. The authors have
    been telling the build which folders are not documents all along and
    nothing was listening. It keeps the unknown key in the config object, so we
    can.

    The two indented lines parse as ONE scalar, not a list (there is no `- `),
    so accept both shapes rather than make authors fix their YAML.

    Entries are written from the repo root (`docs/doc_modules/`); everything
    downstream works in paths relative to docs_dir, so strip that prefix here
    and nowhere else.
    """
    raw = config.get('ignorefiles') or config.get('ignore_files') or ''
    if isinstance(raw, str):
        entries = raw.split()
    elif isinstance(raw, (list, tuple)):
        entries = [str(e) for e in raw]
    else:
        entries = []

    docs_name = os.path.basename(
        str(config.get('docs_dir') or 'docs').replace('\\', '/').rstrip('/'))

    patterns = []
    for entry in entries:
        entry = entry.strip().replace('\\', '/').strip('/')
        if not entry or entry == docs_name:
            continue
        if entry.startswith(docs_name + '/'):
            entry = entry[len(docs_name) + 1:]
        patterns.append(entry)
    return patterns


def why_not_a_page(src_path, abs_key, included, ignore_patterns,
                   fragment_dirs, claimed):
    """The reason this file is not a document, or None if it is one.

    Four questions, strongest answer first:

      1. Does the repo's own `ignorefiles:` cover it? The author said so.
      2. Does anything include it? Then it is a module, and a module has no URL
         of its own - not even when the nav names it. The same content under
         two URLs is the duplicate these repos kept tripping over, and the
         standalone copy is the one whose relative paths do not resolve.
      3. Does the nav name it, or does a page link to it? Then it is reachable,
         so it is a document and nothing below may take it away.
      4. Does it look like a module anyway - matching a default pattern, or
         sitting unused in a folder of proven fragments? Then it is not a page.
         These are guesses, which is exactly why (3) outranks them: the first
         run of (4) dropped a glossary a published page links to, and traded
         two warnings for two others on the zephyr branch.

    `claimed` is the union behind (3): nav entries and link targets.

    Module level and free of MkDocs objects so the rule can be tested on its
    own; on_files does nothing but gather the inputs.
    """
    rel = src_path.replace('\\', '/')
    if not rel.lower().endswith('.md'):
        return None                          # images and other assets: keep
    if _match_ignore(rel, ignore_patterns):
        return 'ignorefiles'
    if abs_key in included:
        return 'included'
    if abs_key in claimed:
        return None
    if _match_ignore(rel, _DEFAULT_MODULE_PATTERNS):
        return 'module pattern'
    if os.path.dirname(abs_key) in fragment_dirs:
        return 'unused fragment'
    return None


def on_files(files, config):
    """Drop everything that is not a document from the page collection.

    A document is what the nav names or a page links to. A module is what
    something includes. This gathers both, plus the repo's own `ignorefiles:`,
    and hands them to why_not_a_page, which holds the rule.

    Nothing about a particular file name or folder lives in the rule: the
    knowledge is configuration - the repo's `ignorefiles:` entries and the
    defaults in _DEFAULT_MODULE_PATTERNS, written in the same syntax, so a
    repo can add to them without a code change here.

    Args:
        files: MkDocs' collection of every file under docs_dir
        config: The global configuration object

    Returns:
        Files: the same collection minus the fragments
    """
    from mkdocs.structure.files import Files

    docs_dir = config['docs_dir']
    project_root = os.path.dirname(os.path.abspath(config['config_file_path']))

    # Where snippet paths resolve from. pymdownx defaults to the project root;
    # most repos set `base_path: [docs]`. Try every candidate, then docs_dir.
    snippets = (config.get('mdx_configs') or {}).get('pymdownx.snippets') or {}
    base_paths = snippets.get('base_path') or ['.']
    if isinstance(base_paths, str):
        base_paths = [base_paths]
    roots = [b if os.path.isabs(b) else os.path.join(project_root, b)
             for b in base_paths]
    roots.append(docs_dir)

    def key(path):
        return os.path.normcase(os.path.normpath(path))

    included, linked = set(), set()
    for page in files.documentation_pages():
        try:
            with open(page.abs_src_path, 'r', encoding='utf-8',
                      errors='replace') as fh:
                text = fh.read()
        except OSError:
            continue
        for ref in _snippet_refs(text):
            for root in roots:
                candidate = os.path.join(root, ref)
                if os.path.isfile(candidate):
                    included.add(key(candidate))
                    break
        # `<!-- include ./docs/... -->` resolves against the repo root, and is
        # what these repos actually use; snippets are the rarer case.
        for body in _INCLUDE_RE.findall(text):
            if 'links.md' in body:
                # Counting these as usage looks right and is not: a links.md
                # sits in an ordinary content folder, so it would make that
                # folder a "fragment folder" and the rule below would withhold
                # 30 real pages on the zephyr branch. The default patterns
                # handle links.md; this set feeds the folder heuristic, and
                # only true content modules belong in it.
                continue
            _prefix, rel, _section, _cond = _parse_include(body)
            if not rel.lower().endswith('.md'):
                continue
            candidate = _resolve_include(rel, project_root)
            if candidate and os.path.isfile(candidate):
                included.add(key(candidate))
        # NOTE: in a preview build there are no directives left to find here -
        # see _manifest_fragments below.
        # Whatever this page LINKS to is reachable, so it is a page.
        for href in _MD_LINK_RE.findall(text):
            if '://' in href or href.startswith('/'):
                continue
            linked.add(key(os.path.join(
                os.path.dirname(page.abs_src_path), href)))

    included |= _manifest_fragments(project_root, docs_dir, key)

    ignore_patterns = _ignore_patterns(config)
    nav = config.get('nav')
    nav_named = {key(os.path.join(docs_dir, p))
                 for p in _nav_paths(nav, set())}
    # Every folder that holds at least one proven fragment. Only consulted when
    # the repo HAS a nav: without one MkDocs builds the nav from the files, so
    # "the nav does not name it" would be true of every page in the repo.
    fragment_dirs = {os.path.dirname(k) for k in included} if nav else set()

    kept, dropped = [], []
    for f in files:
        reason = why_not_a_page(f.src_path, key(f.abs_src_path), included,
                                ignore_patterns, fragment_dirs,
                                nav_named | linked)
        if reason:
            dropped.append((f.src_path, reason))
        else:
            kept.append(f)

    if dropped:
        counts = {}
        for _p, reason in dropped:
            counts[reason] = counts.get(reason, 0) + 1
        summary = ', '.join(f'{n} {r}' for r, n in sorted(counts.items()))
        print(f"✓ {len(dropped)} file(s) not published as pages ({summary}); "
              f"images and other assets kept")
        for p, reason in sorted(dropped)[:10]:
            print(f"    {p}  [{reason}]")
        if len(dropped) > 10:
            print(f"    … and {len(dropped) - 10} more")
        for p, reason in sorted(dropped):
            if key(os.path.join(docs_dir, p)) in nav_named:
                print(f"⚠ The nav names {p}, which is a {reason}. Remove the "
                      f"nav entry, or stop including the file.")

    return Files(kept)


def _switch_off_revision_dates(config):
    """Flow A shows no "last updated" / "created" dates under a page.

    An author's mkdocs.yml may list `git-revision-date-localized` (the image has it
    installed); Material then prints two dates under every page. They are the dates of
    the checkout's git history, not of the document, so the preview does not show them.
    The plugin tests its own `enabled` option before it touches a page, so turning it off
    here, after its own on_config and before the first page, leaves the page without the
    `git_*_date_localized` fields Material draws the dates from, and spares the build one
    `git log` per page. Only this build changes: the author's mkdocs.yml is not edited.
    """
    try:
        plugins = config['plugins']
        names = [n for n in plugins if 'git-revision-date' in str(n)]
    except (KeyError, TypeError):
        return
    off = 0
    for name in names:
        try:
            plugins[name].config['enabled'] = False
            off += 1
        except (AttributeError, KeyError, TypeError):
            continue
    if off:
        print("✓ Last-updated and created dates are switched off in the preview")


def on_config(config):
    """Report a broken in-page link as a WARNING, not as INFO.

    A link to `#some-section` that no heading answers is a broken link in a
    finished document - the reader clicks it and stays where they are. MkDocs
    reports it at INFO, which never reaches a writer: 78 of them sat in main's
    build log unread, including a page linking to `#yocto-build-prerequisites`
    whose heading is actually "Kas Build Prerequisites".

    `not_found` (a link to a missing document) is already WARNING by default.
    Absolute links are left at INFO on purpose: `/rel-26.3/...` resolves at the
    deployed site root, so it is not broken, it just cannot be checked here.

    Only real documents are checked, because on_files has already withheld the
    modules - a fragment is never rendered, so it cannot report anything. That
    is what makes this safe to raise: the noise it would have produced came
    from pages that no longer exist.

    One MkDocs quirk to know about: `mkdocs build -v` SKIPS anchor validation
    entirely (pages.py keeps `links_to_anchors` only when the effective log
    level is above DEBUG), so a verbose build reports none of this. The app
    does not pass -v.
    """
    _switch_off_revision_dates(config)
    try:
        links = config['validation']['links']
        current = links['anchors']
    except (KeyError, TypeError):
        return config

    if current < logging.WARNING:
        try:
            links['anchors'] = logging.WARNING
        except (TypeError, AttributeError):
            return config
        print("✓ Broken in-page links are reported as warnings")
    return config


def on_pre_build(config):
    """
    MkDocs hook that runs once before the build starts.

    We use this to validate that env variables are loaded correctly
    and print them for debugging.

    Args:
        config: The global configuration object
    """
    env_vars = load_env_variables(config)

    if env_vars:
        print(f"✓ Variable substitution enabled: {len(env_vars)} variables loaded")

        # Show key variables for debugging
        debug_vars = ['GSRD_TAG', 'GSRD_DATE', 'COMMON_QUARTUS_VER_S', 'GSRD_YOCTO_BRANCH']
        for key in debug_vars:
            if key in env_vars:
                print(f"  {key} = {env_vars[key]}")
    else:
        print("⚠ Warning: No environment variables found in mkdocs.yml 'env:' section")


# ---------------------------------------------------------------------------
# SVG diagrams: <img> -> <embed>, so the reader can Ctrl+F the labels.
#
# A browser loads `<img src="x.svg">` as an image document and exposes no DOM
# for it, so find-in-page cannot see a single word inside the diagram - measured
# in Chromium: `<img>` has no contentDocument at all, while `<embed>` and
# `<object>` each expose one holding the real text. `<embed>` is the form that
# also survives Fluid Topics (it rewrites `<object>` into an inline `<svg>`),
# so both flows use the same element rather than two.
# ---------------------------------------------------------------------------

_SVG_UNIT_PX = {'': 1.0, 'px': 1.0, 'pt': 96 / 72, 'pc': 16.0, 'in': 96.0,
                'cm': 96 / 2.54, 'mm': 96 / 25.4, 'q': 96 / 101.6}
_SVG_LEN_RE = re.compile(r'^\s*([-+]?[\d.]+)\s*([a-z%]*)\s*$', re.IGNORECASE)
_IMG_TAG_RE = re.compile(r'<img\b[^>]*>', re.IGNORECASE)
_MATH_CLASS_RE = re.compile(r'\b(ft-math|arithmatex|MathJax)', re.IGNORECASE)

# Active content, which decides whether an SVG may be promoted to <embed>.
#
# `<img src="x.svg">` renders the file in SVG secure static mode: scripts never
# run and external references are blocked. `<embed>` renders it as a DOCUMENT,
# where both do - in the origin serving the site. The images come from a
# documentation repository, which this service already treats as untrusted
# input, so an SVG carrying anything executable keeps its <img> and simply
# stays unsearchable.
_SVG_NS = 'http://www.w3.org/2000/svg'
# Namespaces that only ever mean "HTML inside a picture". <foreignObject> is
# refused outright, and these have no other legitimate place in a diagram.
# NOT a rule against every foreign namespace: Inkscape files carry sodipodi:,
# inkscape: and RDF elements, and refusing those would refuse most real SVGs.
_SVG_FOREIGN_NS = ('http://www.w3.org/1999/xhtml',
                   'http://www.w3.org/1998/Math/MathML')
_SVG_BLOCKED_TAGS = frozenset({
    'script', 'foreignobject', 'iframe', 'embed', 'object', 'handler',
    'audio', 'video', 'animation',
})
# A URL is compared the way a browser resolves one. Tab, CR and LF are removed
# from ANYWHERE in it and leading controls and spaces are stripped, so
# `java&#9;script:` - which a regex for the contiguous word never matches - is
# `javascript:` by the time it would run.
_URL_WHITESPACE_RE = re.compile(r'[\t\r\n]')
_URL_LEADING_CTRL_RE = re.compile(r'^[\x00-\x20]+')
_SVG_ACTIVE_SCHEME_RE = re.compile(r'^(?:javascript|vbscript|livescript|mocha):')
# `data:` is an allowlist, not a denylist: a base64 raster in an <image> is
# ordinary in an exported diagram, while any other media type can carry markup.
_SVG_SAFE_DATA_RE = re.compile(r'^data:image/(?:png|jpeg|jpg|gif|webp|bmp)[;,]')
_SVG_EXTERNAL_REF_RE = re.compile(r'^(?:https?:)?//')
_SVG_REF_ATTRS = frozenset({'href', 'src'})


def _svg_localname(name: str) -> str:
    """`{http://www.w3.org/2000/svg}script` -> `script`; `xlink:href` -> `href`."""
    return name.rsplit('}', 1)[-1].rsplit(':', 1)[-1].lower()


def _svg_namespace(name: str) -> str:
    """The namespace URI of a parsed tag, or '' when it carries none."""
    return name[1:name.index('}')] if name.startswith('{') and '}' in name else ''


def _svg_normalised_url(value: str) -> str:
    """The URL as the browser will see it, not as it was typed."""
    v = _URL_WHITESPACE_RE.sub('', value)
    return _URL_LEADING_CTRL_RE.sub('', v).lower()


def svg_has_active_content(svg_path):
    """True if this SVG must not be promoted out of secure static mode.

    PARSED, not pattern-matched. A regex denylist over XML loses to things a
    real parser resolves and we would not see: `<svg:script>` carries a
    namespace prefix, a file declaring UTF-16 is not even the same bytes, and
    `java&#115;cript:` is only a URL once character references are expanded.
    So the file is handed to the parser as BYTES - which makes it honour the
    encoding declaration - and the tree is walked by resolved local name.

    Fails CLOSED: the root must be an `svg` element in the SVG namespace, and
    anything unparseable, carrying an entity declaration, or carrying an
    `<?xml-stylesheet?>` (an XSLT that can build markup of its own, which
    ElementTree drops unless asked for) counts as active. So does an
    unreadable file: refusing costs a search hit, while being wrong the other
    way runs someone else's code on our origin.

    Every attribute is scheme-checked, not a list of URL-bearing names: the
    list is the part that goes stale, and a value that resolves to
    `javascript:` is active wherever it sits.

    stdlib rather than defusedxml, which neither pipeline installs: the two
    attacks it defends are entity-based, and an entity declaration is refused
    here before the parser is handed anything.
    """
    try:
        with open(svg_path, 'rb') as fh:
            data = fh.read()
    except OSError:
        return True
    # Before parsing: an internal entity declaration can expand into markup the
    # parser then treats as real elements, and nests to exhaust memory.
    if re.search(rb'<!ENTITY', data, re.IGNORECASE):
        return True
    try:
        parser = _ElementTree.XMLPullParser(events=('start', 'pi'))
        parser.feed(data)
        parser.close()
        events = list(parser.read_events())
    except Exception:
        return True

    root_checked = False
    for event, node in events:
        if event == 'pi':
            if str(node.text or '').strip().lower().startswith('xml-stylesheet'):
                return True
            continue
        if not isinstance(node.tag, str):
            continue
        if not root_checked:
            # Not an SVG document at all -> not a diagram we are promoting.
            if node.tag != '{%s}svg' % _SVG_NS:
                return True
            root_checked = True
        if _svg_namespace(node.tag) in _SVG_FOREIGN_NS:
            return True
        tag = _svg_localname(node.tag)
        if tag in _SVG_BLOCKED_TAGS:
            return True
        for name, value in node.attrib.items():
            attr = _svg_localname(name)
            if attr.startswith('on'):         # onload, onclick, onbegin…
                return True
            if attr == 'attributename':
                target = value.strip().lower()
                if target.startswith('on') or target.endswith('href'):
                    return True               # <animate> retargeting a link
            url = _svg_normalised_url(value)
            if _SVG_ACTIVE_SCHEME_RE.match(url):
                return True
            if url.startswith('data:') and not _SVG_SAFE_DATA_RE.match(url):
                return True
            if (attr in _SVG_REF_ATTRS and tag in ('use', 'image')
                    and _SVG_EXTERNAL_REF_RE.match(url)):
                return True                   # a document we don't control
    return not root_checked


def svg_intrinsic_size(svg_path):
    """Return (width, height) in px for an SVG, or None if it can't be read.

    `<embed>` has no intrinsic size - without width/height a browser gives it
    300x150 and crops the diagram - so the size has to come out of the file.
    """
    try:
        with open(svg_path, 'r', encoding='utf-8', errors='replace') as fh:
            head = fh.read(4096)
    except OSError:
        return None
    m = re.search(r'<svg\b[^>]*>', head, re.IGNORECASE | re.DOTALL)
    if not m:
        return None
    tag = m.group(0)

    def _len(name):
        a = re.search(r'\b%s\s*=\s*["\']([^"\']+)["\']' % name, tag, re.IGNORECASE)
        if not a:
            return None
        lm = _SVG_LEN_RE.match(a.group(1))
        if not lm:
            return None
        unit = lm.group(2).lower()
        if unit == '%' or unit not in _SVG_UNIT_PX:
            return None
        try:
            return float(lm.group(1)) * _SVG_UNIT_PX[unit]
        except ValueError:
            return None

    w, h = _len('width'), _len('height')
    if not (w and h):
        vb = re.search(r'\bviewBox\s*=\s*["\']\s*[-+\d.eE]+[,\s]+[-+\d.eE]+'
                       r'[,\s]+([-+\d.eE]+)[,\s]+([-+\d.eE]+)', tag, re.IGNORECASE)
        if not vb:
            return None
        try:
            w, h = float(vb.group(1)), float(vb.group(2))
        except ValueError:
            return None
    if not (w > 0 and h > 0):
        return None
    return int(round(w)), int(round(h))


def svg_images_to_embeds(html, resolve):
    """Swap every `<img>` pointing at a readable local `.svg` for an `<embed>`.

    `resolve(src)` maps the src as written to a path on disk, or None. An image
    that can't be resolved, or that carries active content, keeps its `<img>`:
    a diagram that renders is worth more than one that is searchable, and
    `<img>` is the mode where an SVG's scripts cannot run.

    Returns (html, rewritten_count), and warns about each src refused for
    active content so the build says why it stayed unsearchable.
    """
    count = [0]
    skipped = []

    def _swap(m):
        tag = m.group(0)
        src_m = re.search(r'\bsrc\s*=\s*["\']([^"\']+)["\']', tag, re.IGNORECASE)
        if not src_m:
            return tag
        src = src_m.group(1).strip()
        if not src.lower().split('?')[0].split('#')[0].endswith('.svg'):
            return tag
        if src.startswith(('http://', 'https://', 'data:', '//')):
            return tag
        cls = re.search(r'\bclass\s*=\s*["\']([^"\']*)["\']', tag, re.IGNORECASE)
        if cls and _MATH_CLASS_RE.search(cls.group(1)):
            return tag          # a rendered equation, laid out inline
        path = resolve(src)
        if not path:
            return tag
        if svg_has_active_content(path):
            skipped.append(src)
            return tag
        size = svg_intrinsic_size(path)
        if size is None:
            return tag
        w, h = size
        alt_m = re.search(r'\balt\s*=\s*["\']([^"\']*)["\']', tag, re.IGNORECASE)
        label = (' aria-label="%s"' % alt_m.group(1)) if alt_m and alt_m.group(1) else ''
        count[0] += 1
        # width/height are the fallback any renderer understands; aspect-ratio
        # is what stops a narrow screen letterboxing the diagram, since a
        # replaced <embed> has no natural ratio to scale the fixed height by.
        return ('<embed src="%s" type="image/svg+xml" width="%d" height="%d"'
                ' style="max-width: 100%%; aspect-ratio: %d / %d;'
                ' height: auto;"%s>' % (src, w, h, w, h, label))

    out = _IMG_TAG_RE.sub(_swap, html), count[0]
    for src in skipped:
        logging.getLogger('mkdocs').warning(
            "svg->embed: %s carries script or other active content, kept as "
            "<img> (renders, but its text stays unsearchable)", src)
    return out


def on_page_content(html, page, config, files):
    """Rewrite SVG images to `<embed>` after MkDocs has rendered the Markdown.

    Runs here, not on the Markdown, because an author writes a plain
    `![alt](diagram.svg)` and it is MkDocs that turns it into the `<img>`.
    """
    docs_dir = (config or {}).get('docs_dir')
    if not docs_dir:
        return html
    try:
        page_dir = os.path.dirname(page.file.src_path)
    except AttributeError:
        page_dir = ''

    def resolve(src):
        src = src.split('?')[0].split('#')[0]
        base = docs_dir if src.startswith('/') else os.path.join(docs_dir, page_dir)
        candidate = os.path.normpath(os.path.join(base, src.lstrip('/')))
        # Never read outside docs_dir: the src comes from repository content.
        root = os.path.normpath(docs_dir)
        if not (candidate == root or candidate.startswith(root + os.sep)):
            return None
        return candidate if os.path.isfile(candidate) else None

    out, n = svg_images_to_embeds(html, resolve)
    if n:
        logging.getLogger('mkdocs').info(
            "svg->embed: %d diagram(s) on %s kept searchable", n,
            getattr(getattr(page, 'file', None), 'src_path', '?'))
    return out
