const tree = JSON.parse(document.querySelector('#subs').textContent);
const category = document.querySelector('#id_kategori');
const sub = document.querySelector('#id_alt');
function updateChildren() {
    const current = sub.value;
    sub.replaceChildren(new Option('Seçin',''));
    if (tree[category.value]) {
        for (const label of [...tree[category.value], 'Diğer']) {
            sub.add(new Option(label,label,false,current === label));
        }
    }
    document.querySelector('#id_hasar').closest('p').hidden = category.value !== 'Pilot Ekipmanları';
}
category.addEventListener('change', updateChildren);
updateChildren();
