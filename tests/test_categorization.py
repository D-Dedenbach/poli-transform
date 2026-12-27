from utils.categorization_utils import load_categories, load_slug_category_names, get_categories_version


def test_loads_categories_from_configs():
    categories = load_categories()
    slugs = load_slug_category_names()
    assert categories
    assert len(slugs) == len(categories)
    assert get_categories_version() >= 1
