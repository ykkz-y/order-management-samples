// 受注登録・変更画面の明細行操作と金額計算
(function () {
    const TAX_RATE = 0.10;
    const tbody = document.querySelector('#detailTable tbody');
    const format = (value) => value.toLocaleString('ja-JP');

    // 行番号と name 属性の添字（details-n-xxx）を振り直し、金額を再計算する
    function refresh() {
        let subTotal = 0;
        tbody.querySelectorAll('tr.detail-row').forEach((row, index) => {
            row.querySelector('.row-no').textContent = index + 1;
            row.querySelectorAll('[name]').forEach((input) => {
                input.name = input.name.replace(/details-\d+-/, `details-${index}-`);
            });

            const selected = row.querySelector('.product-select').value !== '';
            const unitPrice = Number(row.querySelector('.unit-price').value) || 0;
            const quantity = Number(row.querySelector('.quantity').value) || 0;
            const amount = selected ? unitPrice * quantity : 0;
            row.querySelector('.amount').textContent = selected ? format(amount) : '';
            subTotal += amount;
        });

        // Django のフォームセットに行数を伝える
        document.getElementById('id_details-TOTAL_FORMS').value = tbody.querySelectorAll('tr.detail-row').length;

        const taxAmount = Math.floor(subTotal * TAX_RATE);
        document.getElementById('subTotal').textContent = format(subTotal);
        document.getElementById('taxAmount').textContent = format(taxAmount);
        document.getElementById('totalAmount').textContent = format(subTotal + taxAmount);
    }

    document.getElementById('addRow').addEventListener('click', () => {
        const row = tbody.querySelector('tr.detail-row').cloneNode(true);
        row.querySelector('.product-select').value = '';
        row.querySelector('.unit-price').value = 0;
        row.querySelector('.quantity').value = 1;
        tbody.appendChild(row);
        refresh();
    });

    tbody.addEventListener('click', (e) => {
        if (!e.target.classList.contains('remove-row')) {
            return;
        }
        // 最後の 1 行は消さずに内容をクリアする
        const row = e.target.closest('tr');
        if (tbody.querySelectorAll('tr.detail-row').length > 1) {
            row.remove();
        } else {
            row.querySelector('.product-select').value = '';
            row.querySelector('.unit-price').value = 0;
            row.querySelector('.quantity').value = 1;
        }
        refresh();
    });

    // 商品を選択したら商品マスタの単価を初期値として設定する
    tbody.addEventListener('change', (e) => {
        if (e.target.classList.contains('product-select')) {
            const option = e.target.selectedOptions[0];
            e.target.closest('tr').querySelector('.unit-price').value = option.dataset.price || 0;
        }
        refresh();
    });
    tbody.addEventListener('input', refresh);

    refresh();
})();
