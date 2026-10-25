{{-- ページャ。検索フォーム（GET）の中に置く。ボタン押下で検索条件ごと page を送信する --}}
<div class="d-flex justify-content-between align-items-center my-2">
    <div class="text-muted">
        @if ($paginator->total() === 0)
            <span>該当するデータがありません。</span>
        @else
            <span>全 {{ $paginator->total() }} 件中 {{ $paginator->firstItem() ?? 0 }} ～ {{ $paginator->lastItem() ?? 0 }} 件を表示</span>
        @endif
    </div>
    @if ($paginator->lastPage() > 1)
        <nav aria-label="ページ切り替え">
            <ul class="pagination pagination-sm mb-0">
                <li class="page-item @if ($paginator->onFirstPage()) disabled @endif">
                    <button type="submit" class="page-link" name="page" value="{{ $paginator->currentPage() - 1 }}" @disabled($paginator->onFirstPage())>前へ</button>
                </li>
                @for ($p = 1; $p <= $paginator->lastPage(); $p++)
                    <li class="page-item @if ($p === $paginator->currentPage()) active @endif">
                        <button type="submit" class="page-link" name="page" value="{{ $p }}">{{ $p }}</button>
                    </li>
                @endfor
                <li class="page-item @if ($paginator->currentPage() >= $paginator->lastPage()) disabled @endif">
                    <button type="submit" class="page-link" name="page" value="{{ $paginator->currentPage() + 1 }}" @disabled($paginator->currentPage() >= $paginator->lastPage())>次へ</button>
                </li>
            </ul>
        </nav>
    @endif
</div>
