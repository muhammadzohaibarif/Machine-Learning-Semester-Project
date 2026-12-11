from backend import live_jobs


def test_html_is_cleaned_before_rendering():
    assert live_jobs._plain_html('<p>Python <b>Developer</b></p><script>alert(1)</script>') == 'Python Developer'


def test_only_http_urls_are_accepted():
    assert live_jobs._valid_url('https://example.com/apply') == 'https://example.com/apply'
    assert live_jobs._valid_url('javascript:alert(1)') == ''


def test_fetch_live_jobs_normalizes_and_deduplicates(monkeypatch):
    def fake_get_json(url):
        if 'arbeitnow' in url:
            return {'data': [{
                'title': 'Python Engineer', 'company_name': 'Example',
                'description': '<p>Python and Flask</p>', 'location': 'Remote',
                'tags': ['Python'], 'url': 'https://example.com/job/1',
                'created_at': '2026-12-09', 'remote': True,
            }]}
        return {'jobs': [{
            'title': 'Python Engineer', 'company_name': 'Example',
            'description': '<p>Python and Flask</p>', 'candidate_required_location': 'Remote',
            'tags': ['Python'], 'url': 'https://example.com/job/1',
            'publication_date': '2026-12-09',
        }]}

    monkeypatch.setattr(live_jobs, '_get_json', fake_get_json)
    monkeypatch.setattr(live_jobs, '_cache', {})
    jobs, notes = live_jobs.fetch_live_jobs(query='', region='worldwide')
    assert len(jobs) == 1
    assert jobs[0]['source'] == 'Arbeitnow'
    assert jobs[0]['apply_url'] == 'https://example.com/job/1'
    assert notes
