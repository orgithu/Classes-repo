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
docker run --rm --init \
  --pid=host \
  --network=host \
  -e SERVER=your-server-hostname \
  -e PORT=51543 \
  -e CLIENT_USERNAME=bob \
  -e CLIENT_PASSWORD=your-password \
  -e CERTIFICATE=/app/cert.pem \
  -e HOST_ROOT=/host \
  -v /:/host:ro \
  -v "$PWD/cert.pem:/app/cert.pem:ro" \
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