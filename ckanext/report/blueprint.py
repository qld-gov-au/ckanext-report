
import json
import logging

from ckan.plugins import toolkit as t
from flask import Blueprint, make_response
from jinja2.exceptions import TemplateNotFound

from .lib import anonymise_user_names, ensure_data_is_dicts, make_csv_from_dicts
from .report_registry import Report

report = Blueprint('report', __name__)

log = logging.getLogger(__name__)


def redirect_to_index():
    return t.redirect_to(t.url_for('report.index'))


def index():
    try:
        reports = t.get_action('report_list')({}, {})
    except t.NotAuthorized:
        return t.abort(401)

    return t.render('report/index.html', extra_vars={'reports': reports})


def report_view(report_name, organization=None, refresh=False):
    try:
        report = t.get_action('report_show')({}, {'id': report_name})
    except t.NotAuthorized:
        return t.abort(401), None
    except t.ObjectNotFound:
        return t.abort(404), None
    except Exception:
        log.error("Failed to get report")
        raise

    # remove organization from form arguments
    args = {k: v for k, v in t.request.values.items() if k != 'report_name'}
    org_in_params = args.pop('organization', None)
    rule = t.request.url_rule.rule
    # ensure correct url is being used
    if organization or 'organization' in rule:
        if 'organization' not in report['option_defaults']:
            # org is supplied but is not a valid input for this report
            return t.redirect_to(t.url_for('report.view', report_name=report_name, **args)), None
    else:
        org = report['option_defaults'].get('organization')
        if org:
            # org is not supplied, but this report has a default value
            return t.redirect_to(t.url_for('report.org', report_name=report_name, organization=org, **args)), None

    if org_in_params:
        # organization should only be in the url - let the param overwrite the url.
        return t.redirect_to(t.url_for('report.org', report_name=report_name, organization=org_in_params, **args)), None

    elif org_in_params == "":
        return t.redirect_to(t.url_for('report.view', report_name=report_name, **args)), None

    # options
    options = Report.add_defaults_to_options(t.request.values, report['option_defaults'])
    csrf_field_name = t.config.get("WTF_CSRF_FIELD_NAME")
    if csrf_field_name:
        options.pop(csrf_field_name, None)
    option_display_params = {}
    if 'format' in options:
        format = options.pop('format')
    else:
        format = None
    if 'organization' in report['option_defaults']:
        options['organization'] = organization
    options_html = {}
    t.c.options = options  # for legacy genshi snippets
    for option in options:
        if option not in report['option_defaults']:
            # e.g. 'refresh' param
            log.warning('Not displaying report option HTML for param %s as option not recognized', option)
            continue
        option_display_params = {'value': options[option],
                                 'default': report['option_defaults'][option],
                                 'report_name': report_name}
        try:
            options_html[option] = \
                t.render_snippet(f'report/option_{option}.html',
                                 data=option_display_params)
        except TemplateNotFound:
            log.warning('Not displaying report option HTML for param %s as no template found', option)
            continue

    # Alternative way to refresh the cache - not in the UI, but is
    # handy for testing
    try:
        refresh = t.asbool(t.request.values.get('refresh'))
        if 'refresh' in options:
            options.pop('refresh')
    except ValueError:
        refresh = False

    # Refresh the cache if requested
    if t.request.method == 'POST' and not format:
        refresh = True

    if refresh:
        try:
            t.get_action('report_refresh')({}, {'id': report_name, 'options': options})
        except t.NotAuthorized:
            return t.abort(401), None
        # Don't want the refresh=1 in the url once it is done
        if organization:
            return t.redirect_to(t.url_for('report.org', report_name=report_name, organization=organization)), None
        else:
            return t.redirect_to(t.url_for('report.view', report_name=report_name)), None

    # Check for any options not allowed by the report
    for key in options:
        if key not in report['option_defaults']:
            return t.abort(400, f'Option not allowed by report: {key}'), None

    try:
        data, report_date = t.get_action('report_data_get')({}, {'id': report_name, 'options': options})
    except t.ObjectNotFound:
        return t.abort(404), None
    except t.NotAuthorized:
        return t.abort(401), None

    if format and format != 'html':
        ensure_data_is_dicts(data)
        anonymise_user_names(data, organization=options.get('organization'))
        if format == 'csv':
            try:
                key = t.get_action('report_key_get')({}, {'id': report_name, 'options': options})
            except t.NotAuthorized:
                return t.abort(401), None
            filename = f'report_{key}.csv'
            response_headers = {
                'Content-Type': 'application/csv',
                'Content-Disposition': f'attachment; filename={filename}'
            }
            return make_csv_from_dicts(data['table']), response_headers
        elif format == 'json':
            data['generated_at'] = report_date
            return json.dumps(data), {'Content-Type': 'application/json'}
        else:
            return t.abort(400, 'Format not known - try html, json or csv'), None

    are_some_results = bool(data.get('table', data))
    # A couple of context variables for legacy genshi reports
    t.c.data = data
    t.c.options = options
    return t.render('report/view.html', extra_vars={
        'report': report, 'report_name': report_name, 'data': data,
        'report_date': report_date, 'options': options,
        'options_html': options_html,
        'report_template': report['template'],
        'are_some_results': are_some_results,
        'organization': organization}), None


def view(report_name, organization=None, refresh=False):
    body, headers = report_view(report_name, organization, refresh)
    if headers:
        response = make_response(body)
        for key, value in headers.items():
            response.headers[key] = value
        return response
    else:
        return body


report.add_url_rule('/report', 'index', view_func=index)
report.add_url_rule('/reports', 'reports', view_func=redirect_to_index)
report.add_url_rule('/report/<report_name>', view_func=view, methods=('GET', 'POST'))
report.add_url_rule('/report/<report_name>/<organization>', 'org', view_func=view, methods=('GET', 'POST',))


def get_blueprints():
    return [report]
