#!/usr/bin/env python3
"""Rà soát thu hồi thực phẩm Class I của FDA — dành cho QA nhà nhập khẩu.

Actor trên Apify Store: https://apify.com/longpcvn/fda-recalls-safety-monitor
Python 3, chỉ dùng thư viện chuẩn. Chạy từ thư mục chứa tệp:

    python3 fda-food-class-i-digest.py

Lệnh trên chỉ in JSON đầu vào, không gọi mạng, không cần token và không
phát sinh phí. Để chạy thật, nạp APIFY_TOKEN vào môi trường từ nơi quản lý
bí mật (không dán token vào mã, URL hay lệnh), rồi chạy:

    python3 fda-food-class-i-digest.py --run

Mỗi lệnh --run gửi đúng một yêu cầu, chỉ lấy thực phẩm Class I, tối đa 10
mục. Ở mức 0,002 USD/mục, 10 mục tương ứng 0,02 USD. Script đặt trần
0,02 USD cho mỗi lần chạy Actor; kiểm tra mục Pricing trên Store trước
khi chạy. Đây không phải trần theo ngày/tháng: mỗi lần chạy thủ công hay
qua lịch đều có thể phát sinh phí riêng. Tệp này không cài lịch chạy.

Khi chạy thành công, stdout chỉ chứa mảng JSON của dataset. Dùng kết quả
để QA rà soát hằng ngày: đối chiếu tên sản phẩm, mã lô và phạm vi phân
phối với thông báo chính thức trước khi quyết định xử lý:
https://www.fda.gov/safety/recalls-market-withdrawals-safety-alerts

Kết quả gần đây không đồng nghĩa với mới kể từ lần chạy trước. Script
không lưu mốc, không loại trùng, không tự gửi cảnh báo và không bảo đảm
bao phủ đầy đủ. Mảng rỗng không có nghĩa là sản phẩm an toàn hay không
có đợt thu hồi. Khi lỗi, script báo qua stderr, trả mã khác 0 và không
tự thử lại; nếu hết thời gian chờ, kiểm tra mục Runs trên Apify trước
khi chạy lại vì yêu cầu trước có thể đã khởi tạo một lượt chạy.
"""

import argparse
import http.client
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener


ACTOR_INPUT = {
    "productTypes": ["food"],
    "classification": "Class I",
    "maxResultsPerCategory": 10,
}
RUN_TIMEOUT_SECONDS = 75
CLIENT_TIMEOUT_SECONDS = 100
RUN_URL = (
    "https://api.apify.com/v2/actors/longpcvn~fda-recalls-safety-monitor/"
    "run-sync-get-dataset-items?"
    + urlencode({"timeout": RUN_TIMEOUT_SECONDS, "maxTotalChargeUsd": "0.02", "format": "json"})
)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fail(message):
    print(message, file=sys.stderr)
    return 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Rà soát thu hồi thực phẩm FDA Class I.", allow_abbrev=False
    )
    parser.add_argument("--run", action="store_true", help="Gọi Actor Apify (có thể tính phí).")
    args = parser.parse_args(argv)
    payload = json.dumps(ACTOR_INPUT, separators=(",", ":"))
    if not args.run:
        print(payload)
        return 0

    token = os.environ.get("APIFY_TOKEN", "").strip()
    if not token:
        return fail("Thiếu APIFY_TOKEN trong môi trường.")
    request = Request(
        RUN_URL,
        data=payload.encode("utf-8"),
        headers={
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        with build_opener(NoRedirect()).open(request, timeout=CLIENT_TIMEOUT_SECONDS) as response:
            body = response.read()
    except HTTPError as error:
        error.close()
        return fail(f"Apify trả về HTTP {error.code}; không tự thử lại.")
    except (URLError, OSError, http.client.HTTPException, ValueError):
        return fail("Không nhận được phản hồi trọn vẹn từ Apify; hãy kiểm tra mục Runs trước khi chạy lại.")

    try:
        items = json.loads(body)
        if not isinstance(items, list) or any(not isinstance(item, dict) for item in items):
            return fail("Phản hồi Apify không phải mảng bản ghi của dataset.")
        output = json.dumps(items, allow_nan=False)
    except (ValueError, RecursionError):
        return fail("Phản hồi Apify không phải JSON hợp lệ.")

    print(output)
    if not items:
        print("Dataset rỗng; điều này không xác nhận sản phẩm an toàn.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
