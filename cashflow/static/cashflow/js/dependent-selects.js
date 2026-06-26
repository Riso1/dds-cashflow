function fillSelect(select, items, placeholder) {
    const selectedValue = select.value;
    select.innerHTML = '';

    const emptyOption = document.createElement('option');
    emptyOption.value = '';
    emptyOption.textContent = placeholder;
    select.appendChild(emptyOption);

    items.forEach((item) => {
        const option = document.createElement('option');
        option.value = item.id;
        option.textContent = item.name;
        if (String(item.id) === selectedValue) {
            option.selected = true;
        }
        select.appendChild(option);
    });
}

async function loadItems(url) {
    const response = await fetch(url);
    if (!response.ok) {
        return [];
    }
    const data = await response.json();
    return data.items || [];
}

const typeSelect = document.getElementById('id_operation_type');
const categorySelect = document.getElementById('id_category');
const subcategorySelect = document.getElementById('id_subcategory');

if (typeSelect && categorySelect && subcategorySelect) {
    typeSelect.addEventListener('change', async () => {
        const typeId = typeSelect.value;
        fillSelect(categorySelect, [], 'Выберите категорию');
        fillSelect(subcategorySelect, [], 'Выберите подкатегорию');

        if (!typeId) {
            return;
        }

        const categories = await loadItems(`/ajax/categories/?type_id=${typeId}`);
        fillSelect(categorySelect, categories, 'Выберите категорию');
    });

    categorySelect.addEventListener('change', async () => {
        const categoryId = categorySelect.value;
        fillSelect(subcategorySelect, [], 'Выберите подкатегорию');

        if (!categoryId) {
            return;
        }

        const subcategories = await loadItems(`/ajax/subcategories/?category_id=${categoryId}`);
        fillSelect(subcategorySelect, subcategories, 'Выберите подкатегорию');
    });
}
