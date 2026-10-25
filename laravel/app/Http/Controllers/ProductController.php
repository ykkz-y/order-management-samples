<?php

namespace App\Http\Controllers;

use App\Exceptions\BusinessException;
use App\Http\Requests\ProductRequest;
use App\Models\Product;
use App\Services\ProductService;
use Illuminate\Http\Request;

class ProductController extends Controller
{
    public function __construct(private readonly ProductService $productService)
    {
    }

    public function index(Request $request)
    {
        $cond = [
            'product_code' => $this->stringCondition($request, 'product_code'),
            'product_name' => $this->stringCondition($request, 'product_name'),
            'category' => $this->stringCondition($request, 'category'),
        ];

        $query = Product::where('is_deleted', false)->orderBy('product_code');
        if ($cond['product_code'] !== null) {
            $query->where('product_code', 'like', $this->escapeLike($cond['product_code']).'%');
        }
        if ($cond['product_name'] !== null) {
            $query->where('product_name', 'like', '%'.$this->escapeLike($cond['product_name']).'%');
        }
        if ($cond['category'] !== null) {
            $query->where('category', $cond['category']);
        }

        $categories = Product::where('is_deleted', false)->whereNotNull('category')
            ->distinct()->orderBy('category')->pluck('category');

        return view('products.index', [
            'cond' => $cond,
            'categories' => $categories,
            'products' => $query->paginate(self::PAGE_SIZE),
        ]);
    }

    public function create()
    {
        return view('products.edit', ['product' => new Product(['unit_price' => 0])]);
    }

    public function store(ProductRequest $request)
    {
        try {
            $product = $this->productService->create($request->validated());
        } catch (BusinessException $e) {
            return back()->withInput()->withErrors(['business' => $e->getMessage()]);
        }

        return redirect()->route('products.index')
            ->with('flashMessage', "商品「{$product->product_name}」を登録しました。");
    }

    public function edit(int $id)
    {
        $product = Product::where('is_deleted', false)->findOrFail($id);

        return view('products.edit', ['product' => $product]);
    }

    public function update(ProductRequest $request, int $id)
    {
        try {
            $this->productService->update($id, $request->validated());
        } catch (BusinessException $e) {
            return back()->withInput()->withErrors(['business' => $e->getMessage()]);
        }

        return redirect()->route('products.index')
            ->with('flashMessage', "商品「{$request->input('product_name')}」を更新しました。");
    }

    public function destroy(Request $request, int $id)
    {
        try {
            $this->productService->delete($id, $request->integer('version'));
        } catch (BusinessException $e) {
            return redirect()->route('products.index')->with('flashError', $e->getMessage());
        }

        return redirect()->route('products.index')->with('flashMessage', '商品を削除しました。');
    }
}
