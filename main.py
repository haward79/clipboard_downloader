
import sys
import io
import curl_cffi
import magic
import pyperclip

from PIL import Image
from curl_cffi import Response
from pathlib import Path
from threading import Thread
from time import sleep


EXTENSION_NAME = ('webp', 'jpg', 'jpeg', 'png', 'mp4', 'mov')


def extract_extension_name(s: str) -> str:
    s_ext = Path(s).suffix.lstrip('.').lower()

    if s_ext in EXTENSION_NAME:
        return s_ext

    return ''


def extract_extension_name_from_response(req: Response) -> str:
    content_type = (req.headers['content-type'] or '').lower()

    if content_type.endswith('octet-stream'):
        mime = magic.from_buffer(req.content, mime=True).split('/')

        if len(mime) >= 2 and (mime_suffix := mime[1]):
            return '.' + mime_suffix

    if extension_name := extract_extension_name(content_type):
        return '.' + extension_name

    return ''


def determine_extension_name(url: str, req: Response) -> str:
    if extension_name := extract_extension_name(url):
        return '.' + extension_name

    return extract_extension_name_from_response(req)


def download(url: str, filename_raw: str | int) -> Path | None:
    req = curl_cffi.get(url, impersonate='chrome', headers={'Referer': url}, timeout=600)

    if req.status_code != 200:
        print(f'Download failed: got HTTP status code {req.status_code}.')
        return None

    filename = Path(
        str(filename_raw) + determine_extension_name(url, req)
        if isinstance(filename_raw, int)
        else
        filename_raw
    )

    if filename.suffix == '.webp':
        filename = filename.with_suffix('.png')

        image = io.BytesIO()
        Image.open(io.BytesIO(req.content)).convert('RGB').save(image, format='PNG')
        data = image.getvalue()

    else:
        data = req.content

    with open(filename, 'wb') as fout:
        written_bytes = fout.write(data)

    if written_bytes <= 0:
        filename.unlink(missing_ok=True)
        return None

    return filename


def download_thread(thread_keep: list[bool], start_index: int, urls: list[str]) -> None:
    file_id = start_index

    while thread_keep[0]:
        if len(urls) > 0:
            url = urls.pop(0)
            filename = download(url, file_id)

            if filename is None:
                print('Failed to download file.')

            else:
                print(f'Download url "{url}"\n \\ as file "{filename}" successfully.')
                file_id += 1

        sleep(0.5)


def main() -> None:
    if len(sys.argv) != 2 or not sys.argv[1].isdigit():
        print('Invalid argument: please pass file id.')
        return

    file_id = int(sys.argv[1])
    urls: list[str] = []
    thread_keep = [True,]
    thread_obj = Thread(target=download_thread, args=(thread_keep, file_id, urls), daemon=True)

    thread_obj.start()

    try:
        while True:
            clipboard_data = pyperclip.paste()

            if (
                type(clipboard_data) is str and
                (
                    clipboard_data.startswith('https://storage.risu.io/') or
                    clipboard_data.find('.myppt.cc/') != -1 or
                    clipboard_data.find('.lurl.cc/') != -1 or
                    clipboard_data.find('linodeobjects.com') != -1 or
                    clipboard_data.find('twgocdn.cc/') != -1 or
                    clipboard_data.startswith('https://megapx-assets.dcard.tw/') or
                    clipboard_data.startswith('https://i.imgur.com/') or
                    clipboard_data.startswith('https://api.drrop.cc/')
                )
            ):
                urls.append(clipboard_data)
                print(f'Added url "{clipboard_data}".')

                # Clear clipboard
                pyperclip.copy('')

            sleep(0.5)

    except KeyboardInterrupt:
        thread_keep[0] = False
        print('Program exit.')

        if len(urls) > 0:
            print(f'WARNING: there still has {len(urls)} url in the download list.')


if __name__ == '__main__':
    main()
