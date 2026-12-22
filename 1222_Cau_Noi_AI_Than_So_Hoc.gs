/**
 * =====================================================================
 * CẦU NỐI GOOGLE APPS SCRIPT CHO TRỢ LÝ AI THẦN SỐ HỌC PYTHAGORAS V2.1
 * Tệp: 1222_Cau_Noi_AI_Than_So_Hoc.gs
 * Bảo mật: Không ghi cứng API Key trong mã nguồn — dùng Script Properties.
 * =====================================================================
 *
 * HƯỚNG DẪN TRIỂN KHAI 4 BƯỚC (MIỄN PHÍ, KHÔNG CẦN MÁY CHỦ):
 *
 * Bước 1: Mở https://script.google.com/ → bấm "Dự án mới" → dán toàn bộ mã này
 *         vào tệp Code.gs → bấm Ctrl+S để lưu (đặt tên: "Cau Noi AI Than So Hoc").
 *
 * Bước 2: Bấm biểu tượng Bánh răng (Cài đặt dự án / Project Settings) bên trái
 *         → kéo xuống mục "Thuộc tính tập lệnh" (Script Properties) → bấm thêm 3 thuộc tính:
 *           - GEMINI_API_KEY   : API Key Gemini lấy miễn phí tại https://aistudio.google.com/apikey
 *           - SHARED_PASSCODE  : Mật khẩu chung bạn tự đặt để cấp cho khách hàng (vd: Hong2026)
 *           - GEMINI_MODEL     : (Tùy chọn) mặc định "gemini-2.5-flash"
 *         → bấm "Lưu thuộc tính tập lệnh" (Save script properties).
 *
 * Bước 3: Bấm nút "Triển khai" (Deploy) góc phải trên → "Tùy chọn triển khai mới" (New deployment)
 *         → chọn loại "Ứng dụng web" (Web app):
 *           - Thực thi dưới tư cách (Execute as) : "Tôi" (Me)
 *           - Ai có quyền truy cập (Who has access): "Bất kỳ ai" (Anyone)
 *         → bấm "Triển khai" → cấp quyền truy cập nếu được hỏi → sao chép URL dạng:
 *           https://script.google.com/macros/s/XXXXXXXX/exec
 *
 * Bước 4: Mở web Thần Số Học Pythagoras V2.1 → vào "Tab 6: Hỏi Trợ Lý AI"
 *         → mở "Cài đặt AI (3 lớp)" → dán URL Web App và nhập Mật khẩu chung → bấm "Lưu cài đặt".
 *
 * Lưu ý CORS: Phía web gửi POST với header 'Content-Type: text/plain;charset=utf-8'
 * để trình duyệt không bị chặn bởi yêu cầu OPTIONS preflight của Apps Script.
 */

const DEFAULT_MODEL = 'gemini-2.5-flash';
const MAX_QUESTION_LEN = 1200;
const MAX_CONTEXT_LEN = 12000;

function jsonResponse(payload) {
  return ContentService
    .createTextOutput(JSON.stringify(payload))
    .setMimeType(ContentService.MimeType.JSON);
}

/**
 * Kiểm tra trạng thái cầu nối bằng trình duyệt (GET).
 */
function doGet() {
  const props = PropertiesService.getScriptProperties();
  const hasKey = Boolean(props.getProperty('GEMINI_API_KEY'));
  const hasPass = Boolean(props.getProperty('SHARED_PASSCODE'));
  return jsonResponse({
    ok: true,
    service: 'Cau Noi AI Than So Hoc Pythagoras V2.1',
    configured: hasKey && hasPass,
    message: hasKey && hasPass
      ? 'Cầu nối đã sẵn sàng nhận câu hỏi qua phương thức POST.'
      : 'Vui lòng cấu hình đủ GEMINI_API_KEY và SHARED_PASSCODE trong Script Properties.'
  });
}

/**
 * Tiếp nhận câu hỏi từ web Thần Số Học V2.1 (POST).
 * Body JSON kỳ vọng: { passcode: string, question: string, context: string, model?: string }
 */
function doPost(e) {
  try {
    const props = PropertiesService.getScriptProperties();
    const apiKey = (props.getProperty('GEMINI_API_KEY') || '').trim();
    const sharedPasscode = (props.getProperty('SHARED_PASSCODE') || '').trim();
    const defaultModel = (props.getProperty('GEMINI_MODEL') || DEFAULT_MODEL).trim();

    if (!apiKey || !sharedPasscode) {
      return jsonResponse({
        ok: false,
        error: 'Chủ web chưa cấu hình GEMINI_API_KEY hoặc SHARED_PASSCODE trong Script Properties.'
      });
    }

    const rawBody = e && e.postData && e.postData.contents ? String(e.postData.contents) : '';
    if (!rawBody) {
      return jsonResponse({ ok: false, error: 'Không nhận được dữ liệu câu hỏi.' });
    }

    let body;
    try {
      body = JSON.parse(rawBody);
    } catch (parseErr) {
      return jsonResponse({ ok: false, error: 'Dữ liệu gửi lên không đúng định dạng JSON.' });
    }

    const incomingPass = String(body.passcode || '').trim();
    if (!incomingPass || incomingPass !== sharedPasscode) {
      return jsonResponse({ ok: false, error: 'Mật khẩu chung không chính xác. Vui lòng kiểm tra lại với Tư Vấn Viên.' });
    }

    const question = String(body.question || '').trim().slice(0, MAX_QUESTION_LEN);
    const context = String(body.context || '').trim().slice(0, MAX_CONTEXT_LEN);
    if (!question) {
      return jsonResponse({ ok: false, error: 'Vui lòng nhập nội dung câu hỏi.' });
    }

    const allowedModels = ['gemini-2.5-flash', 'gemini-2.0-flash', 'gemini-2.5-pro'];
    const reqModel = String(body.model || defaultModel).trim();
    const model = allowedModels.indexOf(reqModel) !== -1 ? reqModel : DEFAULT_MODEL;

    const systemInstruction = [
      'Bạn là Trợ lý AI đồng hành về Thần số học Pythagoras theo phong cách ấm áp, rõ ràng, dễ hiểu cho người trưởng thành (38–58 tuổi).',
      'Nguyên tắc bắt buộc:',
      '- Dựa trực tiếp vào đúng các chỉ số trong HỒ SƠ ĐANG XEM được cung cấp bên dưới.',
      '- Văn phong tích cực, thực tế, tôn trọng khoa học, không mê tín dị đoan, không hù dọa, không khẳng định tương lai chắc chắn 100%.',
      '- Trình bày ngắn gọn, có gạch đầu dòng dễ đọc trên điện thoại, đưa ra 2–4 gợi ý hành động thực tiễn.',
      '- Cuối câu trả lời nhắc nhẹ: nếu cần giải đáp chuyên sâu 1-1 có thể liên hệ Tư Vấn Viên: HOÀNG THỊ HỒNG - 0375150507.'
    ].join('\n');

    const endpoint =
      'https://generativelanguage.googleapis.com/v1beta/models/' +
      encodeURIComponent(model) +
      ':generateContent?key=' +
      encodeURIComponent(apiKey);

    const requestPayload = {
      systemInstruction: {
        parts: [{ text: systemInstruction }]
      },
      contents: [
        {
          role: 'user',
          parts: [
            {
              text: (context ? 'HỒ SƠ ĐANG XEM:\n' + context + '\n\n' : '') + 'CÂU HỎI CỦA NGƯỜI DÙNG:\n' + question
            }
          ]
        }
      ],
      generationConfig: {
        temperature: 0.65,
        maxOutputTokens: 900
      }
    };

    const res = UrlFetchApp.fetch(endpoint, {
      method: 'post',
      contentType: 'application/json',
      payload: JSON.stringify(requestPayload),
      muteHttpExceptions: true
    });

    const status = res.getResponseCode();
    const resText = res.getContentText() || '';
    if (status < 200 || status >= 300) {
      return jsonResponse({
        ok: false,
        error: 'Gemini API trả về mã lỗi HTTP ' + status + '. Vui lòng kiểm tra khóa hoặc hạn mức.'
      });
    }

    const parsed = JSON.parse(resText);
    const candidate = parsed && parsed.candidates && parsed.candidates[0];
    const parts = candidate && candidate.content && candidate.content.parts ? candidate.content.parts : [];
    const answer = parts.map(function (p) { return p.text || ''; }).join('').trim();

    if (!answer) {
      return jsonResponse({
        ok: false,
        error: 'Gemini không trả về nội dung phù hợp. Hãy thử diễn đạt lại câu hỏi.'
      });
    }

    return jsonResponse({
      ok: true,
      layer: 1,
      model: model,
      answer: answer
    });
  } catch (err) {
    return jsonResponse({
      ok: false,
      error: 'Lỗi xử lý tại cầu nối: ' + (err && err.message ? err.message : String(err))
    });
  }
}
