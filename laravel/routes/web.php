<?php

use App\Http\Controllers\CustomerController;
use App\Http\Controllers\HomeController;
use App\Http\Controllers\OrderController;
use App\Http\Controllers\ProductController;
use Illuminate\Support\Facades\Route;

Route::get('/', [HomeController::class, 'index'])->name('home');

Route::controller(CustomerController::class)->prefix('Customers')->name('customers.')->group(function () {
    Route::get('/', 'index')->name('index');
    Route::get('/Create', 'create')->name('create');
    Route::post('/Create', 'store')->name('store');
    Route::get('/Edit/{id}', 'edit')->whereNumber('id')->name('edit');
    Route::post('/Edit/{id}', 'update')->whereNumber('id')->name('update');
    Route::post('/Delete/{id}', 'destroy')->whereNumber('id')->name('destroy');
});

Route::controller(ProductController::class)->prefix('Products')->name('products.')->group(function () {
    Route::get('/', 'index')->name('index');
    Route::get('/Create', 'create')->name('create');
    Route::post('/Create', 'store')->name('store');
    Route::get('/Edit/{id}', 'edit')->whereNumber('id')->name('edit');
    Route::post('/Edit/{id}', 'update')->whereNumber('id')->name('update');
    Route::post('/Delete/{id}', 'destroy')->whereNumber('id')->name('destroy');
});

Route::controller(OrderController::class)->prefix('Orders')->name('orders.')->group(function () {
    Route::get('/', 'index')->name('index');
    Route::get('/Create', 'create')->name('create');
    Route::post('/Create', 'store')->name('store');
    Route::get('/Details/{id}', 'show')->whereNumber('id')->name('show');
    Route::get('/Edit/{id}', 'edit')->whereNumber('id')->name('edit');
    Route::post('/Edit/{id}', 'update')->whereNumber('id')->name('update');
    Route::post('/Ship/{id}', 'ship')->whereNumber('id')->name('ship');
    Route::post('/Cancel/{id}', 'cancel')->whereNumber('id')->name('cancel');
});
