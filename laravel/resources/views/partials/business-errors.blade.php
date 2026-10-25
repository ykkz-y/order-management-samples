{{-- 業務エラー（コード重複・排他エラーなど）をフォームの先頭に表示する --}}
@if ($errors->has('business'))
    <div class="alert alert-danger validation-summary-errors">
        <ul>
            @foreach ($errors->get('business') as $message)
                <li>{{ $message }}</li>
            @endforeach
        </ul>
    </div>
@endif
