
import pytest
from ckan.plugins import toolkit as tk
from ckan.tests import factories

import ckanext.report.model as report_model


def _assert_in_body(string, response):
    assert string in response.body


def _assert_status(res, code_int):
    if hasattr(res, 'status_code'):
        assert res.status_code == code_int
    elif hasattr(res, 'status_int'):
        assert res.status_int == code_int
    else:
        raise NotImplementedError('No status for response')


@pytest.fixture
def report_setup():
    report_model.init_tables()


@pytest.mark.ckan_config('ckan.plugins', 'report tagless_report')
@pytest.mark.usefixtures('clean_db', 'with_plugins', 'report_setup')
class TestReportPlugin:

    def test_report_routes(self, app):
        """Test report routes"""
        res = app.get('/report')

        _assert_in_body("Reports", res)

    def test_tagless_report_listed(self, app):
        """Test tagless report is listed on report page"""
        res = app.get('/report')

        _assert_in_body('Tagless datasets', res)
        _assert_in_body('href="/report/tagless-datasets"', res)

    def test_tagless_report(self, app):
        """Test tagless report generation"""
        res = app.get('/report/tagless-datasets')

        _assert_in_body("Datasets which have no tags.", res)
        _assert_in_body('<h3>Results</h3>', res)

    def test_tagless_report_csv(self, app):
        """Test tagless report generation"""
        org = factories.Organization()
        factories.Dataset(owner_org=org['id'])
        factories.Dataset(owner_org=org['id'])

        res = app.get('/report/tagless-datasets?format=csv')
        _assert_status(res, 200)

    def test_tagless_report_json(self, app):
        """Test tagless report generation"""
        org = factories.Organization()
        factories.Dataset(owner_org=org['id'])
        factories.Dataset(owner_org=org['id'])
        res = app.get('/report/tagless-datasets?format=json')
        _assert_status(res, 200)

    def test_tagless_report_refresh_ok(self, app):
        """Test tagless refresh report"""
        org = factories.Organization()
        factories.Dataset(owner_org=org['id'])
        if tk.check_ckan_version(min_version="2.10"):
            user = factories.SysadminWithToken()
            headers = {"Authorization": user["token"]}
            res = app.post(url='/report/tagless-datasets', headers=headers)
        else:
            user = factories.Sysadmin()
            env = {'REMOTE_USER': user['name'].encode('ascii')}
            res = app.post('/report/tagless-datasets', extra_environ=env)

        _assert_status(res, 200)
