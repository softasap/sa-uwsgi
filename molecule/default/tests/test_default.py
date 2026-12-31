import os

import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_hosts_file(host):
    f = host.file('/etc/hosts')

    assert f.exists
    assert f.user == 'root'
    assert f.group == 'root'


def test_uwsgi_binary(host):
    assert host.file('/opt/uwsgi/bin/uwsgi').exists


def test_emperor_layout(host):
    assert host.file('/etc/uwsgi/emperor.ini').exists
    assert host.file('/etc/uwsgi/apps-available').is_directory
    assert host.file('/etc/uwsgi/apps-enabled').is_directory
    assert host.file('/etc/uwsgi/vassals').is_directory


def test_uwsgi_service(host):
    uwsgi = host.service('uwsgi')

    assert uwsgi.is_enabled
    assert uwsgi.is_running
