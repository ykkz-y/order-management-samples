<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>@yield('title') - 受注管理システム</title>
    <link rel="stylesheet" href="/lib/bootstrap/dist/css/bootstrap.min.css" />
    <link rel="stylesheet" href="/css/site.css" />
    <link rel="stylesheet" href="/css/layout.css" />
</head>
<body>
    <header b-rz2ltbm0l0>
        <nav b-rz2ltbm0l0 class="navbar navbar-expand-sm navbar-toggleable-sm navbar-dark bg-primary border-bottom box-shadow mb-3">
            <div b-rz2ltbm0l0 class="container">
                <a class="navbar-brand" href="{{ route('home', [], false) }}">受注管理システム</a>
                <button b-rz2ltbm0l0 class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target=".navbar-collapse" aria-controls="navbarSupportedContent"
                        aria-expanded="false" aria-label="メニューを開く">
                    <span b-rz2ltbm0l0 class="navbar-toggler-icon"></span>
                </button>
                <div b-rz2ltbm0l0 class="navbar-collapse collapse d-sm-inline-flex justify-content-between">
                    <ul b-rz2ltbm0l0 class="navbar-nav flex-grow-1">
                        <li b-rz2ltbm0l0 class="nav-item">
                            <a class="nav-link" href="{{ route('orders.index', [], false) }}">受注</a>
                        </li>
                        <li b-rz2ltbm0l0 class="nav-item">
                            <a class="nav-link" href="{{ route('customers.index', [], false) }}">顧客マスタ</a>
                        </li>
                        <li b-rz2ltbm0l0 class="nav-item">
                            <a class="nav-link" href="{{ route('products.index', [], false) }}">商品マスタ</a>
                        </li>
                    </ul>
                </div>
            </div>
        </nav>
    </header>
    <div b-rz2ltbm0l0 class="container">
        <main b-rz2ltbm0l0 role="main" class="pb-3">
            @if (session('flashMessage'))
                <div class="alert alert-success" role="status">{{ session('flashMessage') }}</div>
            @endif
            @if (session('flashError'))
                <div class="alert alert-danger" role="alert">{{ session('flashError') }}</div>
            @endif
            @yield('content')
        </main>
    </div>

    <footer b-rz2ltbm0l0 class="border-top footer text-muted">
        <div b-rz2ltbm0l0 class="container">
            受注管理システム（Laravel + MySQL サンプル）
        </div>
    </footer>
    <script src="/lib/jquery/dist/jquery.min.js"></script>
    <script src="/lib/bootstrap/dist/js/bootstrap.bundle.min.js"></script>
    <script src="/js/site.js"></script>
    @stack('scripts')
</body>
</html>
