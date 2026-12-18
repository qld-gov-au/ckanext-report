import uuid

from behave import then, when
from behaving.mail.steps import *  # noqa: F401, F403, RUF100
from behaving.personas.steps import *  # noqa: F401, F403, RUF100
from behaving.web.steps import *  # noqa: F401, F403, RUF100


@when('I take a debugging screenshot')
def debug_screenshot(context):
    """ Take a screenshot only if debugging is enabled in the persona.
    """
    if context.persona and context.persona.get('debug') == 'True':
        context.execute_steps("""
            When I take a screenshot
        """)


@when('I get the current URL')
def get_current_url(context):
    context.browser.evaluate_script("document.documentElement.clientWidth")


@when('I go to homepage')
def go_to_home(context):
    context.execute_steps("""
        When I visit "/"
    """)


@when('I go to register page')
def go_to_register_page(context):
    context.execute_steps("""
        When I go to homepage
        And I press "Register"
    """)


@when('I log in')
def log_in(context):
    context.execute_steps("""
        When I go to homepage
        And I expand the browser height
        And I press "Log in"
        And I log in directly
    """)


@when('I expand the browser height')
def expand_height(context):
    # Work around x=null bug in Selenium set_window_size
    context.browser.driver.set_window_rect(x=0, y=0, width=1366, height=3072)


@when('I narrow the browser to mobile width')
def narrow_width(context):
    # Work around x=null bug in Selenium set_window_size
    context.browser.driver.set_window_rect(x=0, y=0, width=900, height=3072)


@when('I log in directly')
def log_in_directly(context):
    """
    This differs to the `log_in` function above by logging in directly to a page where the user login form is presented
    :param context:
    :return:
    """

    assert context.persona, f"A persona is required to log in, found [{context.persona}] in context." \
        " Have you configured the personas in before_scenario?"
    context.execute_steps("""
        When I attempt to log in with password "$password"
        Then I should see an element with xpath "//*[@title='Log out' or @data-bs-title='Log out']/i[contains(@class, 'fa-sign-out')]"
    """)


@when('I attempt to log in with password "{password}"')
def attempt_login(context, password):
    assert context.persona
    context.execute_steps(f"""
        When I fill in "login" with "$name"
        And I fill in "password" with "{password}"
        And I press the element with xpath "//button[contains(string(), 'Login')]"
    """)


@then('I should see the login form')
def login_link_visible(context):
    context.execute_steps("""
        Then I should see an element with xpath "//h1[contains(string(), 'Login')]"
    """)


@when('I request a password reset')
def request_reset(context):
    assert context.persona
    context.execute_steps("""
        When I visit "/user/reset"
        And I fill in "user" with "$name"
        And I press the element with xpath "//button[contains(string(), 'Request Reset')]"
        And I go to dataset page
    """)


@when('I fill in "{name}" with "{value}" if present')
def fill_in_field_if_present(context, name, value):
    context.execute_steps("""
        When I execute the script "field = $('#{0}'); if (!field.length) field = $('[name={0}]'); if (!field.length) field = $('#field-{0}'); field.val('{1}'); field.keyup();"
    """.format(name, value.replace("'", r"\'")))


@when('I create a resource with name "{name}" and URL "{url}"')
def add_resource(context, name, url):
    context.execute_steps(f"""
        When I log in
        And I visit "/dataset/new_resource/test-dataset"
        And I execute the script "document.getElementById('field-image-url').value='{url}'"
        And I fill in "name" with "{name}"
        And I fill in "description" with "description"
        And I fill in "size" with "1024" if present
        And I execute the script "document.getElementById('field-format').value='HTML'"
        And I press the element with xpath "//form[contains(@class, 'resource-form')]//button[contains(@class, 'btn-primary')]"
    """)


@when('I fill in title with random text')
def title_random_text(context):
    context.execute_steps("""
        When I fill in title with random text starting with "Test Title "
    """)


@when('I fill in title with random text starting with "{prefix}"')
def title_random_text_with_prefix(context, prefix):
    random_text = str(uuid.uuid4())
    title = prefix + random_text
    name = prefix.lower().replace(" ", "-") + random_text
    assert context.persona
    context.execute_steps(f"""
        When I fill in "title" with "{title}"
        And I fill in "name" with "{name}" if present
        And I set "last_generated_title" to "{title}"
        And I set "last_generated_name" to "{name}"
        And I take a debugging screenshot
    """)


@when('I go to dataset page')
def go_to_dataset_page(context):
    context.execute_steps("""
        When I visit "/dataset"
    """)


@when('I go to dataset "{name}"')
def go_to_dataset(context, name):
    context.execute_steps(f"""
        When I visit "/dataset/{name}"
        And I take a debugging screenshot
    """)


@when('I edit the "{name}" dataset')
def edit_dataset(context, name):
    context.execute_steps(f"""
        When I go to dataset "{name}"
        And I press the element with xpath "//div[contains(@class, 'action')]//a[contains(@href, '/dataset/edit/')]"
    """)


@when('I go to group page')
def go_to_group_page(context):
    context.execute_steps("""
        When I visit "/group"
    """)


@when('I go to organisation page')
def go_to_organisation_page(context):
    context.execute_steps("""
        When I visit "/organization"
    """)


@when('I search the autocomplete API for user "{username}"')
def go_to_user_autocomplete(context, username):
    context.execute_steps(f"""
        When I visit "/api/2/util/user/autocomplete?q={username}"
    """)


@when('I go to the user list API')
def go_to_user_list(context):
    context.execute_steps("""
        When I visit "/api/3/action/user_list"
    """)


@when('I go to the "{user_id}" profile page')
def go_to_user_profile(context, user_id):
    context.execute_steps(f"""
        When I visit "/user/{user_id}"
    """)


@when('I go to the dashboard')
def go_to_dashboard(context):
    context.execute_steps("""
        When I visit "/dashboard/datasets"
    """)


@when('I go to the "{user_id}" user API')
def go_to_user_show(context, user_id):
    context.execute_steps(f"""
        When I visit "/api/3/action/user_show?id={user_id}"
    """)


@when('I view the "{group_id}" {group_type} API "{including}" users')
def go_to_group_including_users(context, group_id, group_type, including):
    if group_type == "organisation":
        group_type = "organization"
    context.execute_steps("""
        When I visit "/api/3/action/{}_show?id={}&include_users={}"
    """.format(group_type, group_id, including in ['with', 'including']))


@when('I create a dataset with title "{title}"')
def create_dataset_titled(context, title):
    context.execute_steps(f"""
        When I visit "/dataset/new"
        And I fill in "title" with "{title}"
        And I fill in "notes" with "Description"
        And I fill in "version" with "1.0"
        And I fill in "author_email" with "test@me.com"
        And I fill in "de_identified_data" with "NO" if present
        And I press "Add Data"
        And I execute the script "document.getElementById('field-image-url').value='https://example.com'"
        And I fill in "name" with "Test Resource"
        And I execute the script "document.getElementById('field-format').value='HTML'"
        And I fill in "description" with "Test Resource Description"
        And I fill in "size" with "1024" if present
        And I press the element with xpath "//form[contains(@class, 'resource-form')]//button[contains(@class, 'btn-primary')]"
    """)


@when('I create a dataset with license {license} and resource file {file}')
def create_dataset_json(context, license, file):
    create_dataset(context, license, 'JSON', file)


@when('I create a dataset with license {license} and {file_format} resource file {file}')
def create_dataset(context, license, file_format, file):
    assert context.persona
    context.execute_steps(f"""
        When I visit "/dataset/new"
        And I fill in title with random text
        And I fill in "notes" with "Description"
        And I fill in "version" with "1.0"
        And I fill in "author_email" with "test@me.com"
        And I execute the script "document.getElementById('field-license_id').value={license}"
        Then I fill in "de_identified_data" with "NO" if present
        And I press "Add Data"
        And I attach the file {file} to "upload"
        And I fill in "name" with "Test Resource"
        And I execute the script "document.getElementById('field-format').value={file_format}"
        And I fill in "description" with "Test Resource Description"
        And I press the element with xpath "//form[contains(@class, 'resource-form')]//button[contains(@class, 'btn-primary')]"
    """)


@when('I log in and go to admin config page')
def log_in_go_to_admin_config(context):
    assert context.persona
    context.execute_steps("""
        When I log in
        And I go to admin config page
    """)


@when('I go to admin config page')
def go_to_admin_config(context):
    context.execute_steps("""
        When I visit "/ckan-admin/config"
    """)


@when('I log out')
def log_out(context):
    context.execute_steps("""
        When I press the element with xpath "//*[@title='Log out' or @data-bs-title='Log out']"
        Then I should see "Log in"
    """)


@when('I submit the main form')
def submit_form(context):
    context.execute_steps("""
        When I press the element with xpath "//div[@id='content']//button[contains(@class, 'btn-primary')]"
    """)


# ckanext-report


@when('I go to my reports page')
def go_to_reporting_page(context):
    context.execute_steps("""
        When I visit "/dashboard/reporting"
    """)
