from yclients import YClientsAPI as BaseYClientsAPI
import ujson
import httpx


class YClientsAPI(BaseYClientsAPI):
    """Расширенная версия YClientsAPI с поддержкой get_record"""

    def get_record(self, record_id: str) -> dict:
        """
        Получает данные записи по её record_id.
        Использует эндпоинт: GET /api/v1/records/{company_id}?record_id={record_id}
        """
        url = f"https://api.yclients.com/api/v1/records/{self.company_id}"
        params = {"record_id": record_id}
        response = httpx.get(url, headers=self.headers, params=params)
        return ujson.loads(response.text)