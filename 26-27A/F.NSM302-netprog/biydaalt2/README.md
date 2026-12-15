# Host Monitoring Client

Энэ Docker image нь зөвхөн telemetry client-ийг ажиллуулна. Container ажиллаж
байгаа төхөөрөмжөөс хандах боломжтой monitoring server урьдчилан ажиллаж байх
шаардлагатай.

## Build

```sh
docker build -t host-monitor-client:latest .
```

Нийтэлсэн image нь `orgilest/host-monitor-client:latest`. Өөр төхөөрөмж дээр
дараах командаар татаж авна:

```sh
docker pull orgilest/host-monitor-client:latest
```

## Run

Server-ийн TLS certificate-ийг client төхөөрөмж рүү хуулсны дараа дараах
командыг ажиллуулна:

```sh
docker run --rm --network=host \
  --add-host=telemetry-server:172.16.62.1 \
  -v "$(pwd)/config.json:/app/config.json:ro" \
  -v "$(pwd)/cert.pem:/app/cert.pem:ro" \
  orgilest/host-monitor-client:latest

```

`SERVER` утгад server-т хандах боломжтой hostname эсвэл IP address-ийг оруулна.
TLS certificate нь мөн тухайн hostname эсвэл IP address-д хүчинтэй байх ёстой.
Server-ийн `51543` port нь client төхөөрөмжөөс хандах боломжтой байна.
`--pid=host`, `--network=host` болон read-only root mount ашигласнаар client
зөвхөн container-ийнх бус, Linux host-ийн processes, connections болон disk-ийг
шалгах боломжтой.

Telemetry report-уудын хоорондын хүлээлгийн хугацааг `INTERVAL`-аар тохируулж
болно (анхдагч утга: 5 секунд). Container ажиллах үед credentials болон
certificate-ийг өгнө; эдгээр нь Docker image-д агуулагдахгүй.

## Local dashboard

Серверийн төхөөрөмж дээр `admin.py` ажиллуулаад `[3] Start dashboard` сонгоно.
Дараа нь тухайн төхөөрөмжийн browser-оос `http://127.0.0.1:51515` хаягийг нээнэ.
Dashboard нь host, сүүлийн 30 секундэд мэдээлэл ирсэн эсэх, telemetry-ийн
статистик, сүүлийн alert болон `logs/server.log`-ийн сүүлийн мөрүүдийг 5 секунд
тутам шинэчилж харуулна. Энэ нь зөвхөн тухайн серверийн localhost-д холбогдохоор
тохируулагдсан.

`[4] Exit` сонгоход dashboard server зогсоно.