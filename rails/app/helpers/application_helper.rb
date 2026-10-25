module ApplicationHelper
  BADGE_CLASSES = { "received" => "text-bg-primary", "shipped" => "text-bg-success" }.freeze

  # 3 桁区切り（金額の列は decimal 型なので整数にしてから表示する）
  def number(value) = number_with_delimiter(value.to_i)

  def format_date(date) = date.strftime("%Y/%m/%d")

  def format_datetime(time) = time.strftime("%Y/%m/%d %H:%M")

  # 受注ステータスのバッジ
  def status_badge(order)
    tag.span(order.status_label, class: "badge #{BADGE_CLASSES.fetch(order.status, 'text-bg-secondary')}")
  end

  # 入力欄の class。エラーがある欄は赤枠にする
  def input_class(form, attribute)
    form.object.errors.include?(attribute) ? "form-control input-validation-error" : "form-control"
  end

  # 入力欄の下に出すエラーメッセージ（先頭の 1 件）。jQuery Validation もこの span に表示する
  def field_error(form, attribute)
    message = form.object.errors[attribute].first
    tag.span(message, class: "text-danger small #{message ? 'field-validation-error' : 'field-validation-valid'}",
                      data: { valmsg_for: "#{form.object_name}[#{attribute}]", valmsg_replace: "true" })
  end
end
