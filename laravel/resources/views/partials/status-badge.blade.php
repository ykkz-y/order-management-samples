@php
    $badgeClass = match ($order->status) {
        \App\Enums\OrderStatus::Received => 'text-bg-primary',
        \App\Enums\OrderStatus::Shipped => 'text-bg-success',
        default => 'text-bg-secondary',
    };
@endphp
<span class="badge {{ $badgeClass }}">{{ $order->status->label() }}</span>