const filterType = document.getElementById('id_operation_type_filter');
const filterCategory = document.getElementById('id_category_filter');
const filterSubcategory = document.getElementById('id_subcategory_filter');

function updateFilterOptions() {
    if (!filterType || !filterCategory || !filterSubcategory) {
        return;
    }

    const typeId = filterType.value;
    const categoryId = filterCategory.value;

    Array.from(filterCategory.options).forEach((option) => {
        if (!option.value) {
            option.hidden = false;
            return;
        }
        option.hidden = Boolean(typeId) && option.dataset.type !== typeId;
    });

    if (filterCategory.selectedOptions[0]?.hidden) {
        filterCategory.value = '';
    }

    Array.from(filterSubcategory.options).forEach((option) => {
        if (!option.value) {
            option.hidden = false;
            return;
        }
        option.hidden = Boolean(categoryId) && option.dataset.category !== categoryId;
    });

    if (filterSubcategory.selectedOptions[0]?.hidden) {
        filterSubcategory.value = '';
    }
}

if (filterType && filterCategory && filterSubcategory) {
    filterType.addEventListener('change', () => {
        filterCategory.value = '';
        filterSubcategory.value = '';
        updateFilterOptions();
    });
    filterCategory.addEventListener('change', () => {
        filterSubcategory.value = '';
        updateFilterOptions();
    });
    updateFilterOptions();
}
