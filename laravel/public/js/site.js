// data-confirm 属性を持つフォームは、送信前に確認ダイアログを表示する
document.addEventListener('submit', (e) => {
    const message = e.target.dataset.confirm;
    if (message && !confirm(message)) {
        e.preventDefault();
    }
});
