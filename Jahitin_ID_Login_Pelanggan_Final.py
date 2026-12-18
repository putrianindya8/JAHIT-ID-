import streamlit as st, sqlite3, hashlib, json, shutil, glob, base64, io, secrets, string
import pandas as pd
from urllib.parse import quote
from datetime import date, datetime, timedelta
from PIL import Image
import os, re
from contextlib import closing

# Auto-refresh bersifat opsional; bila paket belum terpasang, aplikasi tetap berjalan.
try:
    from streamlit_autorefresh import st_autorefresh
except Exception:
    st_autorefresh = None

# Logo Jahitin ID (tertanam di file ini supaya aplikasi tetap satu file; dipakai di favicon, login, sidebar, dan nota)
LOGO_B64 = "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAQDAwMDAgQDAwMEBAQFBgoGBgUFBgwICQcKDgwPDg4MDQ0PERYTDxAVEQ0NExoTFRcYGRkZDxIbHRsYHRYYGRj/2wBDAQQEBAYFBgsGBgsYEA0QGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBj/wAARCAFoAWgDASIAAhEBAxEB/8QAHQABAAIDAQEBAQAAAAAAAAAAAAEGBQcIBAMCCf/EAF4QAAEDAwIEAgUHBwUIDwYHAAEAAgMEBREGQQcSITFRYQgTInGBFDJCUpGhwRUWI2JysbMzQ4KS0RckoqOy0uHiCRglJzc4RFNUVmNzdZTwKDQ1RXTCNkZVZISk8f/EABkBAQADAQEAAAAAAAAAAAAAAAABAwQCBf/EADsRAAIBAgMECAQFBAAHAAAAAAABAgMRBCExEkFRcRMiMmGBkaHRFDOxwQUjUuHwFUJy8TRigpKissL/2gAMAwEAAhEDEQA/AO51IUYU7qktuTjqoQHr1RCAibIhIRN0QWCbIEQAonxRARupC+FVWUlBSvqq2oip4GD2pJXBrR8SqTV8Q5bhVmg0ZZqi7T9jUOaWws89vvIWetiqVHKbze7VvwLadGdTsrIvZIawuc4ADuT0wqxdeIWlrU8wm4fLKgdPU0g9Yc+Ge33rEN0Rf7+71+sdQzOiPUUFEeVg8ie33H3q0WjS2n7E0C12uCF4/nSOaQ/0j1VHSYmt2IqC4vN+S+7LNijDtPafdp5/sVn86dc3zpp7Soo4T2qbg7HTxwcfip/M7WN266g1pJHGe8FAzlHuz0H3K+/SySm6fAbWdacpeNl5Kw+J2flxS9X6lLpuFmlIzz1cVXXP3dUTnB+DcLNUukNLUWDS6ft7CNzCHH7TlZpNlbTwWHp9mC8iuWIqy1kz5R09PCAIYIox4MYG/uX1wmyLSkloVakBN+6ndFJB+HxRyNxJGx48HNBWOqtNaerTmrsdvmJ3dA3P2hZTZN1xKnGeUlc6jJx0ZUKzhlpGqBMdDLRuP0qaZzcfA5Cx40HqK0gnTetKyJo6iCrHOz3f+gr/ALoFkl+HYdu6jZ8Vl9LF8cVVWTd135/UoJvPEeyj/dWwU13hb3moXYdjxwP7F7rZxJ01XS+oq5ZrZU5wY6xvKAf2u324VvXgudktF5h9XdLdT1Q8ZGe0Pc7uPtXPw+Ip50ql+6WfqrP6k9LSn24W5e2h7Y5YpoWywyskjd2exwcD8Qv2qBNw9rrRM6q0ZqCpt7883yWd3PE7y/8A9BX5Zr272CoZSa2sU1O09BX0jeaN3mR2+w/BPjnTyxMNnv1j57vFIn4bbzoy2u7R+XsbB37p8V47ddLddqIVdtrIqmE/SjdnHkR3B8ivWt8ZKSvF3RlaadmSibIpAQIiEBERCQm6KN0BKIiAHsibIgCZ6oiAJsm6nrhARsoz1U7JhCRuijdAUIJTZB4rF3zUVr09bjV3OoEYPSONvV8h8Gjf9y5nONOLlN2SJjFydorMyTnNawucQAOpJOAAqXdtfskrjaNI0TrzcScczB+hj8yd/uHmsayj1RxBcJ7k+WyWAnLKVn8rUDxd5eZ6eAPdXm02a2WShFHbKSOnjHfl+c8+Lj3JWDpK2K+V1YcXq+S3c35GrZp0e31pcNy5v2KjSaCrLxUtuOubk6vmBy2jhcWxR+XT8Me8q7UlHSUFG2loaaKngb2jiaGgfYvv4oD0WmhhadHOKzerebfiU1K06naeXDcD2RNlK0FI3UKd1CEhNkTbCAn4KE2UoERuiIgCJjoiAIiboQNlGylEA6L8SwxTwuhniZLE8Ycx45gR5gr6KD5I1cnkUa48PG01cbpo6vfZq7uY2uJif5Ebe7qPJfO368rLXcG2fXNuNvqD0ZWxjMMvn07e8dPcr5uvLcLbQXWhdR3KkiqYHd2SDPxHgfMLz5YJ03t4Z7L4f2vw3c0aliNpbNZXXHf5+56IpYp4GTQyMkjeOZr2EEOHiCO6/S11UWPUmhpnV2lpH3Kz55prZMeZ7BuWHf3jr4gq2ad1Ra9S0PrqGQtmaP0tNJ0kjPmNx5hWUcWpS6KqtmfDjye/6nFShsrbg7x/mpmk+CbputhQE2RNuyAJuiboQEREA2RNkQkhT1ToiC5HVSMoVCAlE2Q+SAFQh2VL1Vq6oguLdM6YYKq9zeySOraYeJ2zv16DufBU168KEduf7vuRZTpSqPZievVGs4LFIy20EBuF5mIbFRx9S0nsX47e7ufLuvDYdE1EtyGotYz/AJQujiHMgccxU/gAOxI+wefdZLSujqXTzH1tQ/5bd5xmesf1OT3Dc9h95+5WbZZaeHnWkquI8I7lz4v0W4ulVjTWxR8Xx9kCm6JuvQMoUqB3U9PFAR1UpsiEBFCHvlAOq8V0u9qsdsfcL1dKO20bOjqisnbDGP6TiBnyVe4l6+tfDLhjc9Y3Vjp2UjQ2ClYcOqZnHEcYPme52AJ2Wo9H8ErjxLjg4gekFNPdrnWNE9JptsjoqS2xO6tY5jSCXYIy3Ix9IuOcdJb2VTm77MVdm0qDjLwnulw+Q0HEfTM9RnlDBXsbk+RdgH7VdmPbI1r2ODmOAc1zTkEbEHcea1xcuAPBi6Wc2yfhvYo4COUPpYTBI3zD2kOB+K1lZGXz0ceMlh0TJdqy7cNdTzGmtz65/PLaarIwzm+qSW9OgIOcAtOVk9DnbnDt6dx0t1QAp2JB7ouS8nrhRumyIAc9k3TdOiAdU2TdEA6pum6ISgmET4oQR1wqdqTRRqaz8u6an/Jl6j9oPZ0ZN5OGxPjvurlsm6pr4eFeOzNft3osp1ZU3eJUNLa1F0qzZb5B+T71EeV0LxytlPi3z8vsyrfuq5qrSNDqaja4n5NcIRmnq2dHMOwOO7c/ZssVpfVdbHc/zW1Yz5PdY/Zimd82pGxz4nx396yU686E1RxDunpLj3Pg/qXzpxqxc6Xivbu+hedlHXCBF6JkCY6om6EhETohARNkQDdERCRumyKEBOyKFV9aar/N+2x0tvj+UXerPq6WADmOT05iPAbeJ+KqrVo0YOpN5I7pwlUkox1PHrHVlXTVsemNNRmovdT7OW9RTNP0j5469ew6nZZPSWk6TTVvJz8ouEwzU1burnnuQCfo5+3uV8NFaUOn7c+ruL/lF5rD6yqqHHmIJ68gPgN/E/BWkLLh6MqkviK2u5fpXvxfgXVaiiuip6b3x/YbYREW8zIJundCgHimyZUICdlK/OeinPTKBhRkBfCtraO3W+evuFTFS0lPG6WaeZ4YyNgGS5xPYALnyXiZxU40XWstnBOji09pinkMEusbrGeaYjv8nYQf3F3iWdlKjcqnUUOZYuN+mb5qviHwvt4tss2l6S9OuV5qHlrIYmxtb6sSFxAwcuwOvcraMmrNLMefW6osbHZyQ64Qjr/WWk4PRM0rdwyr4k621frO4E8z5KquMMWd+Vo5iB/SWaZ6J/AdkPq/zMlcPF1wnJ/yl07WsVRVS7klr3m5KeppqyljqqOpiqIJBzMmheHsePEOHQj3LRHpXTRu0BpC1QN57pXapo2UTW/P5hnmI/rN+0Lc2ndP2TRmjKDTtkhFHabZB6qBkkhcIoxk+052wySSVojTj5uO3pPt13E1x0LokvpbRMegrq5w9qZmdm9HA7BsfiVEVvOqzvFQ3s33LqXTcdTKyTUdna9ry1zXV0QIIPUEc3Qr8DU+mcZ/OSze/wCXw/5y0pcfRC4Y1RmlobhqGiqJSXuldUMqAXE5JIezr1PiufOKfo/6m4XQOur3U93sDnhguFPFymEk4AmZ15M9gQS0npkHoq22jfClTm7KWfI7u/OfTP8A1ks3/n4f85Pzn0yP/wAyWb/z8P8AnL+YAgj5f5Nn9UIYIyf5OP8Aqhc7Zf8AB95/T/8AOfTP/WSzf+eh/wA5Pzm0zn/8R2bH/wBdF/nL+YHqI89I2f1Qv0yl9ZI2KKnEkjyGtYxmS4noAAB1J8E2x8F3n9Pfzm01/wBY7N/56L/OT86NMBvXUtmH/wDPh/zlyhoL0RbndrdBc9dXP8iMkaHi20kLZKkA7SOPssPkA4jfC2hB6JXCKOMNnhvlSfF9cG/c1gXV2Z5Qpp22vQ3dSVlHX0wqKCsp6qEktEsErZGkjuMtJGV9z3Vb0PofT/DzSMemtNRVEVvZNJO1s8xldzPOXe0R2VkXRS7XyCIgQgIo7qUBGOqwOq9K0WqLT6mb9DVxe1T1LfnRO/s8Qs+irq0oVYOE1dM6hOUJKUXmUnSWqas3J+k9TtMN4pxiOR3apbsQdzjr5jzyrrsqzrLSw1DbmT0bhBdaX26WoB5Tnvyk+BO+xUaM1Q++2+SiuTPUXijPq6mEjBdg45wP3+B94WPD1JUZ/D1Xf9L4rg+9eqNNWKqR6Wmua4d/ItCbqD5KV6BlCIiAbIoPZEBKFE65QIIUKjOBnOPehBjr7eqTT9hnula79HGPZYD1kcezR5lVPRFkrLhcZNcaiZzV9X1pYnDpTx7EDbI7eXmV5Gf74uvHOdl2nbO/DR9Gpl/s/D3rZGABgdB4Lzaa+Lq9K+xHTvfHw0XmbJ/kQ2F2nr3Lh7jdTlN0XpGQIijZBcbKd0TdCAo2UpshKGygpspQHP3H2au1zxJ0XwHt9VLS019c653meE4cKSEk8vxLHn3hq3nabTbbFYqSzWeiioqCjiENPTRDDY2DsB+J7k5JWlL478mf7IfpapqmtEV00tPSUz3f84xzyWjzwPvW+CupaIopK8pSetzVer9U6y/OW7DTJEdBYI2SVQIaRKSMnOepAGwx0BK2LR3ekqdLwX2WaKnpJKZtU+WV4ayNhbzEucegA8SqC+6UtsrNaQS0lRUPuV0+QN9THzCMupnuDnn6LAGnr4kDdUuq4Tao4qU+n6XUurJ6DhzT2ymeLHbj6uavnGS/1z9mD2cdz3wB3WDCuTqNyet/R2NmIaULQWat6q+Zi9Uap1F6RmqJeH/Daee36DpZeS/aoLC0VYH8xT5+cD4b9zhvzugNM6asuj9KUOmtPUTKO20UXq4Ym9fMucfpOJyST3JK+1lsdo03YKWx2G3U9vt1KzkhpqdvKxg/EnuSepPdZDdbm9yMtOnZ7UtSF5bnbaG82artN0p2VFFVxOgnheMh7HDBH/rfC9fXKYUFp/MbVmn6jSuurxpypcTJb6ySm5j9JrXey74twfisQVtP0k6ZtJ6TOoeRuBMymnwPF0DM/eFqsdlS0ezTd4psnC3t6Kuj6bUPFyov9dGJYbDTieJjhkfKJCWxk/sgPcPMBaK+iuvfQ6o42aE1RXhmJJbjFCXfqthzj7XlTFZleJlam2jpIdk+iidcK08kFETdAE2T4ogGyJ1wiAbohQd0BBVE1tZay31set9PMxcKMZqYQOlRFvkbkDv5eYV86qNuuCPNUYmgq8Nh+D4Pcy2lVdOW0v8AZj7HeaS/WOnulEf0co6sJ6xuHdp8wsjutbsDuH3EP1eS3T94floJ9mml/s6/YfJbI3VeErupFxn245P35PU6r01Bpx7LzX87hnqmyDui1lIREQMJuiIAqVxBvdRT0NNpu0uJud1d6lob3ZGejj5Z7e7KuNRUQ0tLLU1EgZDEwve89g0DJK1/oWmm1Fqe467r2ECUmnoWO+gwdCR8MD3lywY2cpbOHg85ei3v7LmacPFK9WWkfV7i4afsdLp3T1PaqQezGMvfvI8/Ocff+7Cyhwm2EytsIRhFQirJGeUnJ7T1CIi6OQmyJsgCjCKUJCIiAhTsnvRAab9IbRd7vWkLVrjR3N+dOj6v8q0TWDLp4hgyxY3yGh2N8Ebq78OOINi4ncO6HVthlHqp28s9OXZfSzAe3E/zB7HcEHdWzsRg9fFc+6y4d6w4W65reKPBSjjq6asJlv8ApHqI6wDJdLAB2f3OB1BJLcglq6WasUSThLbWj19zYVC9rbhxIxkFkhccdO9OVYNDMczhnYGP7ihjz9mVToLs2S38QLkynfCaq2wVoik+cz1lJzcrvMZwfcrxpJpboCyB3f5BDn+oF5+GXXtz/wDZm+r2b8voZrbum6bp0ytxnCFE2QHBvpPgD0lbsR3NJSH/ABQWoBstu+k+c+ktdgP+iUn8ILUeeg9yplqevS7EeQ6Y812Z6IDccH72c97y7+DGuM8gDsuzvRBx/cbvB6//ABl/8GNTHUrxfyzoJMJsmytPLBRM5UoD8opRCRsiDsiBhRupRCAmybJsgMRqWxQai01U2ubAc8c0Un1JB80/b38iVheHl+qLjZJbPdMtudrd8nma49XNHRrvux8PNXAjp0Wu9YNfpTXNv1pSMIpp3fJrg1o6EbOPwH2tC87FroJrFLRZS5cfB+lzXh/zYui+a5/ubFCL8xvZJE2SNwexwDmuHYgjoV+l6JkCJsiAISieeQEJKHxJr6iogt+kLcf78u0oY/H0YgepPvP3Aq5W2gp7XaKa3UjQ2GnjEbfPG/x7/FUfSYOpOI941ZIOampj8joifDsSPh/lLYQ7Lz8H+bOeJe/Jcl7vM1YjqKNFbs3zfsNlCnPRR1XoGUlE3RCAo2UpshIRNkQEbqR2TCbIAoKlChBG6JunYoDSmsr3S2jVfEGkq5y19wt1OynbjPM7lAP3En4Ly3XjXdeGGo4bdrvQ1xh0U6lpRbtUW5hnjbmFnM2dgPQh3MOmDjHQ91geMseOKdcXHDX00J/wMfguh6Snhm07T0k8McsL6Zkb4pGhzHt5AMEHoR5Fedg5fnVE93u2aMVF9HBxdn+yPHprVmmdZWNt30rfKG70Tv56kkD+Q+Dh3afJwBWZBWk9SejZpeS+O1Nw2u9w4e6i6uFTZnkU0h8JIMgY8mkDyKwp4l8ceFJ9XxX0MzV1hi6HU2lxmRjfrSwYHx6M95Xp7N9DD0rj2147jobKKk6D4u8O+JdMJNHaoo66fHt0Lz6qpj8QYnYd08RkeauudlzaxapKSumcG+k+3/2lbrk/8jpP4S1COw9y2/6UOB6Sd0J/6HSfwlqHuB4YVUtT2aPYjyDicYIXZvogn/eavH/jL/4Ma4xOfguzvRB6cGbwcf8Azl/8GNI6lWK+WdB7Jso2Uq08wbhM9eybogBKIoQknZPcmyd0II3UpuiAbJsgTZAFjb7aYb5p2rtU/Rs8ZaD9V3cH4HCyR9ygrmcFOLjLRnUZOLTRS+G12lqdOTWStJFdaZDTSNd3LcnlP3EfAK67LXd0H5scaKC6sHJQ3lhp6g9gJOgBPx5T9q2IOmyxYCb2HRlrB28Nz8jRioraVSOks/f1GeiJsi3mUKt67vBsmhK6pY/lmlb8nhO/M/p09wyfgrHste63H5b4hab0sOsIk+WVA8h2z8Gu+1Y8fUcKL2dXkubyNGFgpVFtaLN+BZdGWf8AIeiKCgLcS+rEsvm93U/vA+Cz2yA9eyLRSpqlBQjolYqnNzk5PeERFYcDdERAE2RQgJTdE3QkDumECIAiKEBKJv3UIQc7caYCeJ5Lu0lJD+IXQ0DeSkiYOzWNH2ALQnGmMnijbmgfylLCP8a4Lf2MZHh0Xn4RWrVeZqrP8uBOFAyHZBIUqN16Bmsav11wA4b66ndcJbS6x3vPMy8WQilqGu+seUcrz7xnzVIEfpFcHKc+qMXFvTEPXlcTDdYGfeZMD9v4LohflTtPQpdGN7xyZwJxKrmcZOJlZq3SLXmodTQwz6eqx6m40z4mcrh6o/yo6Z/RknxaFqyQGKZ0TwWPYeVzHDBaR3BGx8lvX0ldQUf+2DuFlvenqS5UEVNSyRzwYpa6nc6MEuiqGjOc9eWQPb5BUl9JFerU+tq5qnW9vgj5n1cLGwahtjBvKzJbVxt+tl4x9KNcOKk8jfTxFShFdLG8eK+6Nf56ZBXZ/og5/uMXf/xl/wDBjXI1w09JDaxfbPWQ3iwvcGNuVMCBG49o54z7UL/J3Q/Rc5dceiD/AMC93wc/7tSfwYlyk1KzL684zpbUXdHQeyKB2U7Kw84hSiIAgREA2RCEQDdQpRCUEPZEQMJhEQgqXEi1G56AqpIsiooyKqJw7gt7/dn7FmdN3Rt60nQXQODjNCC/9sdHfeCsjJHHNE+GUBzHtLHA7gjBVE4ZPkoYbzpmYnnt1Y7kB+o4n8Rn4rz5/lYuL3TVvFZr0uao9eg1+l38H/EX7ZEx0RegZSPxVA0xm8cXdR3tx5o6QCjhP3H/ACT9qvNZUNpLdUVbzhsMTpCfcCfwVN4U07m6HfcJf5WuqpJnHx64/Arz8T18RSp8Ly8lZerNVHq0py5Lz/0XgKdkUL0DKNlKjZSgG6IiAbpsiIB0TdCiE2CJuiEEKdk2RAMKFO6IDR/F+Ln4qaeHQ+siib/j/wDSt4OGHuHmVp3itDz8VNIdM87mN/x7f7VuN2Oc+9Y8OvzanNF9XsQIREwthSFBCnplChBwX6T5x6S12x3+SUn8ILUcFVV0VZDWUVRLT1ULg+KaF5Y+Nw7Frh1B9y256UAz6St1z2+R0nf/ALoLUJHQe5VPU9il8uPIuVu1D+Vroa+puFNpvUbmmM3iOEGiuLT3iuFOAWkO3la3ze0/OHS3o16n0zaWXTh9WW92m9TVFWbiLXJKJKepa6No56OTJ54yGcwblxAPQuA6cbublmD9q6R4Q8LqDiv6NdTC+vnoNQWW8yOsV3Y8h9C8RxvDAR1ERcSS0diS4de/cJ3dpHn4rDdEnUpZcVufszsDZNlqTgnxRuer4LporXFMKDXenH+oudOQB8pZnDahgHQg9M46ZII6OC22u2rGWE1NXRKY6pumVB0EREAz0RNkQkIm6IAOybImyEBERCSN1Quln4+/Viu9H9r2j/V+9X5UDiMPkN30zqBoANLXCJ5/Vdg/gVg/EerTVX9LT9bP0Zpwuc3Dimi/7IhxnA7It5lK5r2qNJw3u8ucF0Hqwf2iG/ivvoykFFoCz02MEUrHH3u9o/vWC4sSubw9NOD1qKqOP95/BXOjh+T2+npwMCOJjPsaB+CwR62Mk+EV6tv7Gp5YdLi36JH3UbIgW8zWCJsm6AboiboAmyIgCboU3QXCImThAEUKUICJvhN0BqviZDz8UtCuH0qrlPwljK2oepWuOIUXrOJfD94//UXt/wAg/gtjDss9FWqT5r6Fs31Y/wA3koiLQVDKbIiA4L9KAgektdcf9DpP4QWovojPgtu+lB/xl7sf/wBpSfwgtQ/RHuVUtT2KPYjyJOcdSMLs/wBEHA4KXbA/+dSfwYlxhg9858l2h6If/Ardf/GpP4MSR1KsV8sj0hKWXh9qfTPH2xQFtVaKuO33tkYx8qoZTy+14luS0H9Zv1Qt+09RBV0cNXSyiWnmjbLFIOz2OALT8QQqTxotsN39HbWtDOwPa60TyAO+sxvO0/a0L4cC7nUXf0bNE19WSZnWqKNxO/Jlg+5oV7zR40erUa45mwd1KJ1yuS4BERANkTZChI3TdRupQBNkRAETqnXPVAFS+KVL8p4bVUjR7UEscw8sOx+KueTlYXWFOKnQN4hIzmle77Bn8FlxsNvD1I9z+hdh5bNWL70e+1VPyywUNX/ztPG/7WhFiNCVHyrhzaJCSS2D1ZP7JI/BFZh57dKM+KX0OKsdmbjwZguKbuaksFJnpNcm5+GB+K2C757h5rXfEwc140mzxuI/exbDPzz71mw+eJrP/H6F1X5NPx+o3REW8zEKSnTCISN0TdEICIiAbJunRN0A3UKVGEA6YRNlPuQDfomETIQFF1xF6ziBoE47XWT+Fn8FeR80FVTVUQfrPRbsfNucp/8A67/7FaxjAVVNdaXP7I7k8o/zeSiborStDdERAcE+lBn/AGzF2/8ApKT+EFqPYLbvpQf8Za7dP+SUn8ILUeOg9yplqexR7EeQ6YyO67P9EP8A4Frt4flqT+DEuMD2xhdneiLIyPgdd5pXsjjbeJXOc8gBoEMeSSewHipjqVYr5ZbfSO1NFpn0btR/pMVd0iFpo2DvJLMeXA9zec/BW/h1px+keEmmtMytxLb7dDBKP+05QX/4RctLW6qPpEekFS3mnj9bw40TUl9NM4exdLgMYcPFrcA/sgfXXSByepOSeuVe8lY8Wn15ua00QQ90Khcl43TClEA2RNkQEbqURAE2RNkJCIh7oCN15bpGJrFXRHqH08jcf0CvWvlUgGimB3jcPuK5mrxaJWTRUOFkhk4Y0efoyyt/wv8ASi+XCj/g5YM9BVSgfciy/h3/AAtPkvoXYr50+bPJxMPLeNJu8Lj+LFsQ/PK17xUaW0+n6vHSG4tJPh2P4LYR+eVxh8sTWX+P0Oqvyafj9Qmybp1W8zDHRE2RAERPegHTCjZSoQMnKZ69lCndAiM9eylR1UoCMrw3m9WnT1iqb1fLhT2+30zeeapqHcrWD+09gB1J6Be7BJwBknoAuFfSN4oz674hS6etlW/837LM6GONh9mpqG9HzHxwctb4AE7qG7FtKl0krGwNael5K2vko+H+n4HwMOBcLvzfpPNsLSMD9o58gqRSeldxZir/AF1SdPVUOcmB1vLB7uZr8rSHLhQe3RV7TPQWHppWsdt8LvSK0rxEvNJZdTWuCx34S5oi9/rIJpCCMRvPVjyCRyu75wCey3t2C/lcMiRrw5wc0gtc04LSOxB8V/RXgxqyr1rwPsN+uMnra50TqepkPd8kTiwuPmcAnzJXcXcx4iioZrQvqJui6MwUKSvz8EIOC/Sg/wCMvds/9EpP4QWpObDM42W5/SOs92vnpS3ahsluqK2obRUjnMhbzco9SMucezW+biB5qjWSwWr8pGi5ZNXXiNvNJabJMBS04Hd1VW/Ma0b8mR+uFXsuTyPS+Ip0acXN7vEwFrstzvMc01LHFDRU2DVXCqk9VTUrfGSQ9B5NGXHYFbw4Z6S1VxM0C7QGkrhcrPw5fVOqLxqOSH1Mt4eQ0OhpmHqIsMAwc+Lz9Ba4vt6tLBFT3aS3ahmo+tHZbc0x2O3O8cDBqn+LicHd7x0XW/ozVVzuPAWK63eplqKiruNS8OfgBrGlrGtY0ABjByYDWgAbBdxtF5amLEOrXjeS2Y8N758DZWmNM2PR2kqHTWm6COhtlFH6uGBm3i5x7ucT1Lj1JKzGyDomykqSSVkQpRN0JCJuiEDZE2TZAETdEJCbImUAREQBfKpPLRTnwjcfuK+q8V3l9Rp+vm+pTSO+xhXM3aLZMVdpFT4TgjhywneqlI+5F9+GEfquGdESPnySP6/tY/BFl/DlbC0+S+hbivnT5s8/FqIu4fCoHeCqjf8AvH4hXOjmFTb6eoHaSJrx8QCsDr6k+W8N7vEBkth9aPe0h34FevSFUKzQdoqQQeakY0nzA5T+5cQ6uMkuMU/Jtfc7lnh49zfqkZr4psiBbzNYJhEQgKFOE3QkjqnVSiEEeCndEQBEwoQlFZ4iXyXTXCTU1/gdyzUVtnmiPg/kIaf6xC/mk0uOPWOJf9Jx3O5X9FOOFJLW+jjrSCHPP+S5HjH6pDj9zSv52nGPa+1VzPQwaybDjvnHvWUj0zqWe2m4Q6cu76MDmNQ2jkMePHm5cYW//RW4XWjULq7X2oKOKtgoqj5Jb6eZgdGZQA58rmno7l5mgA9MknYLr4FzRytJAxjAOBhFG6Jq4rYlZI/lxaLVcr9dae12Wjmrq+odyQ08DeZzz7vDxJ6Ddf0U4UaMl0Bwgs2l6mRklXBG6SqdGctM0ji94B3AJxnyWdtml9N2a61t0tNht1DW1zuepqaanax8x/WIH3LLLpRsZq9fpFZLIlOqx17vln03Yp71f7pS22304zLVVUgYxvlk9z4AdTstFy8ctccTrjNZ+Aej5KijY8xS6tvkZho4z4xsPzj78n9VdpNmKdWMcnqb0vd+sum7PJdtQ3aitdDGMuqayZsTPgT3PkMlaVrPSNqtWVk1o4G6GuWtKxruR1znY6mt8J8S44JHvLV9bF6NlvuF5Go+MWqrlxCvRPMIqx7oqGDyZCD1H2D9Vbst9uoLTbIrZaqGmoaOIcsdNSxNijYPJrQAFOS7zi1SfcvU4T4n3e/RarrbXxdvlRer6BFJU2GxkUNtjJYHMbLK0c82GkdAOnbnWuLjqG5V9ALZE2nt1oa7mZa7dH6imB8XNHWR36zy4+as3G2ubdvSH1fWscHMFxdC0g56RtbH/wDaVRc9MKqU2z2MNhadNKSWfHefhzgwcx+K/olwMtUlm9HbSVJKzkkfQCpe07GVzpP3OC/n5Z7LU6j1LbLBRtJnuFXFSMA8XuDc/AEn4L+n9HSQUFvp6CmAbBTRNhjA2a1oaPuCiBzjZZJH22TZQpCsMARN0QAIiITcbIiIQETdEJCImyEA9k3REA6rB6yqBS8PrxMTjFK9v9b2fxWbVL4q1Bh4a1MLT7VTLHCB4+1k/wCSsuOnsYepLuf0LsPHaqxXejJ6Hg+T8ObRHjvTh/8AWJP4osraqb5HYKGk7epp44/saAitoQ2KUY8EjipLam5cWfWupm1lsqaNw6TRPi/rNI/FU7hRVOl0GaGX+UoqmSBw8OuR+8q853WvtIgWjirqaxH2Y6hwrYQd89Tj4P8AuWTEdTEUqnG8fNXX0L6XWpTjyf2+5sDIUqFIXoGYZ6IiZ8kA3ROilAQo2UqPBCCURRlAE2UogPFd7bT3rT9fZ6rHqa2nkppM/Ve0tJ+9fzCvNsq7Hf6+w3FhZV0E76SYEY9pji0n44z8V/UkgYXJPpV8LJILn/dPstMXQT8kN2Yxv8m8ANZMfJww1x8Q3xXMlvNeEqKMnF7zYvonVFLJ6PDKWBwMlNdKpswHfmcWvGf6JC3kFxX6KnEGHTWvarR10nZHQ35zTTvecBlU0ENGf12+z7w1dp58vgpi7oqxEXGowVRuKPFHT/C3STbndA+ruFS71NutUB/TVsvYNaOpDQSMux0yB1JAVsvF3t9g07XXy6ziChoYH1NRKfosaCT8enTzwtE8GdNVnErWs/pAa7pC6pqHOh0zb5erLfStJAlaD9I9cO8eZ24x2ktWZKk3dRjqxpzg/qvifeoNcekBVGdgPrLdoyncWUlC09vXAH2n47jOfrH6I37S0lLQUMNFQ00NLSwNDIoIGBjI2jsGtHQD3L7YU91DdzqFNQ01IC8l2udNZbFXXmseGU9DTyVUjjs1jS4/uXrJ6rQXpUa+jsPC/wDMyinAuV+9iUA9Y6Vpy8nw5iA0eXMoZdCLlJRRxfV1811uVTdJ3Ey1cz6h5Pfme4uP3lfjOG5KRxhsXT7ll9LaYves9WUem7DSmorat3K0fRYPpPedmtHUlUJ3PY0Rur0UNCOvnEWo1vVwk0VkaY6cuHR9U9pAx+wwk+9zV2gAq1oLRlr4f6At+lrUOaKlZmWYjDp5XdXyHzJ+wYGysuequSsjya1TpJXCJkeCZUlQRM9Uz1QBEHmEygGyJsiAHuijITPVASiJsgCIhQAqg8RB8vvWmbCMO+U1vrHj9VuB+JV96Kg9Lv6QAxl0Voo+p2D3D/X+5YPxHrU1S/U0vW79EasJ1ZufBNl/ONgibIt5mIOd1QNXYsvE7TuovmwzONFO4efQZ+DvuWwFVeIlpdduH9ayJpM9MBVREDrlnU4+GVi/EKblQbjqs1zWZfhZKNRKWjyfiWrHcJssNpW7i+aOt9zDgXyRASY2eOjvvH3rMrVTqKpBTjo8ymcXCTi9UMoo6qV2chFHXKdc7oBlNlI7Kq1PEPS9LxVo+Hstxj/LVVTPqGRBwIaWkYid9V7m8zgD3DT5ZEpN6Fq6qFOEQgKFKBCRsvNcLfRXS1VFtuNNHU0lTG6GaGQZbIxwwQR4L09UQhHD3Gn0e7toOqm1HpKOpr9N83rCIsunt3XPtY6lg2eO2/idn8FPSUtd4oKTS/EG4MpLq0Nip7tMcQ1mwEjuzJPM9HeR79IuAIwRkEYwtJ8Q/Rl0LrOSa4WTm0xdpMudLRxh1PKT9eHoBnxaR8Vza2hpVWM1s1PM+HpQ1c9bw50/oOhqXRT6tvlPbjyHq+EEOfjxGeRbpt1uo7PZ6W026FsNHRwspoI29msY0NaPsAXJf9zr0hOG1Tb2W+ntus7TbphUUdPI1lYIHt6h0UcuJYnf92Vn4vSp1XZZvk+tOEFypHNOHyQGWAf1ZWY/wlO2tClYV7TlFp3On8lN1zU/0zNHAFsejr4ZcdGvqIGjPvz+Cqt99LDXF8a6k0Zo6K384IE5a+unHmGhoaD7wU2kWLD1HuOkOIXEjTPDbTEl2v8AVt9cWn5NQRuHr6p+zWN8PFx6D7l/PzWGr7xr7W9fqm9vHyiqf0ib8yGMdGxs/VaPt6ndXBnC3jXxJv0l8rNO3usqqkj1lddz8nbj3yYw0eDRgeC2zoz0QB66Or19qLmYMF1ttBIDvJ0zh2/Zb8Vy7s00+jo5t5nO+j9E6n15qNlk0xbZKycnMjvmxQN+tI/s1vv6nYFd08IuD9l4VaedHE9tde6to+W3EtwXY6iOMfRjB27k9TsBcNN6V07o+yNtOmbRTWyjB5jHA355+s5x6ud5kkrMdVKjYz1sQ6mS0GOqlEXRnCbImyAIiboAoU9UQEbInXCkNc75rSfcMoCN1O6jrlOqAfBTsoHZTsMIAnVE67oD8SSMhifNI4NjY0ucTsAMlUThoySubetTzt9u41juQn6jTn8cfBZHiRdXWzQNSyJxE9Y4UsYHc83fHwB+1ZjTdrFl0lQWzGHQwgP/AGj1d95K8+f5uLjHdBX8XkvS5qXUoN/qdvBfvYymyKdkXoXMwUOaHNLXAOaRgg7hSncoDXuh3OsGsrzoyXIiY81dGTuw9wPgR9hWwh2VC4hU9Raq6160oW5fb5hHUgfTiccdftI/pK70tTBV0UVXTyCSGZgkY4bgjIXn4L8pyw7/ALdP8Xp5Zo1YjrqNZb9ea/lz69Mpsibr0DKeOiu1quNXV01uudHVzUcnqamKCZsjoH/VeActPkV9qyso7db5664VUNLSwMMks87wxkbR3LnHoAqG3hjHY+LdZxD0bVxUVbcYXRXO2VAcKWtcSCJMtBdG8OGSQCDk9Bkqnau4O8ReKF5Z+f2vbfb7DFJzR2awwSOb03c6THM/9ZwONgFB2oxb1yKxrbj/AKj1rqE6F4G2+qq6qbLH3dkeHlvYuiDukbB/zr8eQHdWDhv6M9lsTmag13Wz3vUbpBUc0NTIyOmkzzczXgh8kgPXnJx4DdbW0VoLS3D6wfknS9sZSxuwZp3HnmqHD6Ujz1cfLsNgFZFFuJ1KrZbMMkSTk5KKE6Z7ropClAiAbImyYQDooTHVEBWtRU/rdW6UeT0jrpT/AIlx/BWUlzo+RxLm/Vd1H2LGXOnMt5ssgGRFUyOJ8P0Lx+KyarhG0pPj7I7k7pHjdaLS6T1jrVQF/fmNNGT9uF6Yoo4BiCNkQ/7Nob+5fTdN1YcXI6k5Jz5lSgTyQDuERN0ARMdUQBERAERTugITdF4rtUV9JZKqptdu/KNbHGTBSetbEJX/AEWl7ujRnudhndAYPVl/vtKW2TRtrguWoJ2c4NU8spaKMnAmqHDrjIPKxvtPIOMAErTuo+CnG+/udcarjYZK75zaWAT0lOw+DfVnDR/RWK0Vx01BobX9x0lxrs5ts9ZVOqjcmRY9UX9BzgZEkIADWvbnlAAOeuOmqaop6yjiq6SoiqKeZgkilieHskaezmuHQg+IXOTL3tUtDkm08VuL3BXWNPYeLEFbd7NKcCeZwmfybyU84/lMdyx3X9krrK3XCiu1opbpbaqOpoqqJs8E8Zy2RjhkOHwKxmrdJWPXGkqrTmoqRtRR1A6H6cL/AKMjD9F7e4PwPQlUngBQ3Sx8K6zS12lM0livVbbI5MdHRseCCPLLz02zhSsiJyjOO1azNpAKR2TZTspKSCoPZSV4L1daeyWCrutSf0dPGX4+sdh8TgLmclCLlLRHUU5NJFLuxOpuM9BZ2+3Q2dnymoGxk6ED/JH2rYfU9SqRw0tc8On6i/1/tVt2lNQ5x7hmTyj45J+IV32WPARbg60tZu/huXkX4ppSVNaRy9/UImyLaZh8E3RFJJ5q+ip7lbKi31bOeCeMxvHkR/6KpXDuuqKCav0VcnH5TbXkwk/TiJ7jy6g+5yvyoWvrfVW2totcWhmaq3kNqWD+dhPQ592SPcfJefjYum44mP8Abr3x3+Wpqw7U06Mt+nPd56F8yp6Lx2y40t3s9PcqJ/PBOwPadx5HzB6L2LfGSklJaGVpp2Y7Ifch6pupBHZO/QAkrC6rut7sulqm6WDTzr/VwDnNvZUCCSRu/IS0guH1d+uOuAfLHZrveqFrtT3J0UUrPbtlqkfBEMj5r5uksmPIsH6qC289lZqS309a+30bZ7pcGfOo6Bolez/vHZDIh+24fFaNreJXEW9emDbNCWOup7bb6UNbcqSENqmcob62Uvc5o9sNLWZbgAnHVbVqr1ScMtJVf5XjYy0UMEk9JVxxhjZC1pcIZQ0ACU4wH9pPJ3Q6f9FWx1d2rtU8VLy0vrbnUvpYpHbku9bO4eXMWN/olQ+BdBJRcmdLZ6/gnTwRN8BSUDZN1GT2UoBuiEoN0BBa0kEgZHbOybKcdE2QBETdAE7IiAhTumyIBlE3RANk2REAT4Ih6jGSPMbIDwm82sajbp/5dCbo6nNX8kDsyCEODecjYZcAM99s4K9uVyhxR0jqrgpxQp+MOkrjcLvQzy8lx/KEpmkaX9DHK/HWJ46Ndj2HAD6q6Q0VrKya90VR6msMxfTVAw6Nx9uCQfOjeNnNP29COhUJlk4WSktDya94d6X4kaaNo1JRc5Zk09ZFhs9K8/Sjd+9p6HcLm6kuXEr0X9SMtt2ik1DoWpmIiezIYM7xk59TLuYz7LtvEdebLyXO2W692eotN3oYK6hqWGOanqG8zJG+BH49xsjRMKmzk80Vyz8SdKaj0fDqDTlwiuYqHCKCiY4NnfOe0LmHq13jnoAC7OBlZrT9pNmsTKWWRstTJJJU1UrRgSTyvL5HDy5nEDyAVB4W8EdO8M9QXq80n99VdZO9lHJJ7TqSkzlsQcepcfpO3AA8c7SzlEcy2U7R0GUz0RNlJygtd62kfqbWFt0TSSH1IcKmvLfotHYH4ZPvIVyv15prBp+putV82Jvst+u49Gt+JVc4e2eoioKnUl0HNcrq/wBc4kdWx5y0eWe/uwvOxj6accKt+cuX7vLzNWHXRxdZ7slz/YuUMccMDIYWBkbGhjWjsABgBftQFOF6CyMgRNkUgKN1OEQDdfiWOOaF8MrGyRvaWua4dHA9CCv2mEauSa30/UP0PrqbSVZI78l1zvXW+Z/Zrj9DP3e8DxWyFgdWaag1Pp91G8iOpjPrKabeN/8AYex/0LHaH1NUXSmmst6b6m9UBMczH95GjoH/ANvwO687Dv4ap8PLsvs/ePhu7uRrq/nQ6VarX39y3p1TdN+q9ExkdVHVfrdQgOfPSw1bLQ8PLbom3uL66+1IdJEw+0YY3DDcfrSFg/olbd4eaUi0Rwwsml4wOeipWtncPpzO9qR3xeXfcq5rPg3YNU8TNPa8hDKa7WythmqQ4Ex1sTDkNcNntwC12+MHYjZPXuTlQlmWykthRQ65VN4qavodEcI71fa7DnfJ3U1PCTgzTSAsYwfEknHYNJVyXJnGO51/GL0hrdwu0+2eqtVme51b8lc3LnjBneC4huWN/RtyR7RI3RsUo7Us9DZXo31XEi6cMobxrK+ivtkwLLbHVQl1UWNPL6x0uerCQQA4E9M5wt1dcgeKxGn6uxvtUdssnLBHQRNg+QPYYpaVjRyta6N2HN6DvjB2JWmvSj1ybDoS3aUtM0ovl1qo54XU7i2WCOJ4Ie0t6hzn8rW4/WTRC3STy3m/Nx1Uqp8OrbrG16AoabXV+/K95MbXyyGFrDDkD9GXD+UI7FxAJOVaHyMiifLK8MYxpc5xPRoAySpK2rOx+8+aLyW+5W27UQrbVcKSupnDImpZmysPxaSF6tkIJTdRunxQEooPmpQDZMoo2QE7qeq+Us8EHIZ5oohI4MYZHhvO49mjPc+Q6r6b4KAbqNlStSzazt/ELT1bDd6Nmk5awUtdSxUuKhrntLYnOlcSDGZeVpDQ0jmb1Iyrrg9EJaJTdMIO6EHmuFuobvaam13Oliq6OqjdDPTyjLZGOGCCFyX/ALuei3xq/wCVV+g70/8AaPKPu9fED/Tb93XqrHEHR1BrvhxdNNV9PHMZ4XOpnPPKYp2gmN4d9Eh2OvgSN1DRbTns5PRmdt1wobvZ6a62uriq6GqjEsFREcskYRkEFela+4RcLoeF+im2x13q7lXTYfUvfK8QRuPUthiJwxud8czu58FsJEVysnkOuUTfZFJAUdcKeypmudRVdNFFpuxZkvVw9hgYesLD3cTscZx4dTsqcRXjQg5y/wB9xbSpupLZRibgXa/4hx2qJ3NYrQ/nqXg9Jpe3L+Hu5itkABoDWgAAYAGyw2l9O02mNOQ22Ah8nz55d5JD3Pu2Hks1jqqcHQlBOpU7cs39l4HeIqKTUYdlae/iOqbIg7LYZwiIosAiJupARMIgIVL1tpurlni1Vp4mO80Q5i1o/wDeGDYjcgfaOngrqoPkqcRQjXg4S/0+KLKVR05bSMLpbUtFqixsrqbDJm+zPAe8T/D3eBWa6Kgansdx09eTrHSsWXA5r6JvzZm7uAH3/aN1bbHfLfqG0MuFvkDmno+Mkc0bt2u/9dVRhsRLa6Ct216rivutxbWpRt0lPsv07iJb1BTahZaqyJ9P69oNNUPI9XO7dgOzh4HvssnsvNX0FHc6B9FXQtmhf3aehBHYg9wRsQsTQz3a03KO03Jk1fSSnlprixvM4fqTAdjjs/sd1c5ypytPNPR8O5/Z+ffWoqS6upYNlG6lOmVeVGveMXEGbh1wzrbrRW+tqbhLG6Gkkip3PhgkPQSSvHRgbnIz3IwqL6LehPyLw7m1zcgZbpqE+sZK/q5tMHHlyfF7svP9Fb6e1r2OY9rXMcOVzXDIcPAjceS89BQUNrt0VvtlHDSUkIIjggYGMYCScNaOgGSegUWzLFO0NlHiv9FZJba+53oinZQxOm+XseYpaVjQS5zZG4LQACcZwdwVzFwgt1fxl9Iq4cTb+6eqtFke1tF8pa3LnjPydhDQG5a39I7AHtEeKtnpS6zvlFo2HRVpslzZBdZWMqbo6Llp5GZHLAyQH5znY5s46DHXK2zwy0PS8POGNs0xDyunhZ62smaP5aof1kd7s+yPJoUassi9iF97Ldv5rFanvcGmtE3fUNSQI7fRy1Rz0yWsJA+JwPisrutIelTqQWXgQ+1seBNeauOlwD1MTP0sn+S0f0lLKqcdqSRUvRG0fTmxXnXtdTA1lRVGkpX9QGNa3mlcB2yXPDc+DcLpvZUrhBps6T4Haas0jOSoFG2oqBv62X9I7Pxdj4K7IlZE1ZbU2yi2i6cTbxqS8ObbNOW+yQV0tLQSVgqHVNUxjuX1ha0gNaSDg74yBjqapoDjNqPXmu9RaYo9KWlktkLw+odcJWMm5ZTEOUeqcRktJ67LczTyva52xBJ9y5c9Ez+/NZcQbueplliGf2ppn/2I2dRScZO2hvTSesrnftU33T160pU2GutDYHu56plRHUMl5+V8bmgZb7B7jy6EFW7pgr8+qiE7phGwSuaGF4A5i0EkAnwyT08yv1spKm7mjNM8XNcXj0nKrhfd7dYaCnoDO6aamZLI+obGwObyl7sN5g5pzg46ree3Vcv3w/kD/ZIbRU45WXSGFp8/WUz4v8pgXUA6gKEWVUlZrgag49cLLXrvSUN0ZJHb7tQzxEXFwc4MhLuR3OAfmt5g7I6jlJC1lZeLnE/gnfIdJ8X7RVXW055Ke5Md6yXlHTMcp6TNH1XYePHZdTVlJT19uqKGrbzQVEToZR4tcC0/cSq9R223au4eiyart1Nc2s5qKugqWB7XSxExl3kTgOBGD7QwUaJhUytJXRFBetNcTeH1TLpu809dSVcRiE0Rw6CTu3naerHNcGnBA7LMWG6OvOmqO5SMDJpox66MfQlB5ZG/B7XD4LmvVPAXW3Da/wAms+CN5rXtb7UlqLw6cN78oz7NQz9Vw5vDJV89H/ibU68g1Jb7xb47dd6KrbUzUrOZoHrW4kIa7qz9IxxLT2L1F88xKmtnai7o3RupwMqFO66KQmEQIBsoOMKdlX6+tudyuctlszJKVsRAqrlIzAjyM8kQPzn437BV1Kigr6vgdwg5MyEV2pptQPtNO180kTC+eRg9iE9OVjj9Y98bAdV789V5LZbaK0W5lDQw+ribknJy57j3c4nqXHclfG+Xug09ZpblcJOWNnRrB86R2zW+a5U3CDnVdvoiXFSlswR5dU6kpNM2N1bMPWTvyynpx3lf4e7xKw+idN1tM+bUuof0l5rvaId/MMP0R4Ht7hgeK8mmbLcNQ3saz1MzGetBROHswt2cQftHievgr/sslGMsTNV6itFdlf8A0+/hwRfUkqMeijq9X9vcbomEXomUBMdE3UoQRsiIhI2TdMKUIIREQDZQmylAQVr2+6duGl71Jq3SMZcw+1W21vzZG9y5o+/A7dxuFsLHVAs+Iw0a8bPJrR70y2lVdN9z1XExGntSW3U1qFbbpeowJYXfPid4Efj2Ky/YKjag0hX0d3Op9GPbS3EdZqTtHUjcY7ZPh2PkVk9LayotRNfRzRmiukPSajl6EEdy3PcfeFTRxMoyVHEZS3PdLl39xZUopx6SlmvVfziWc9l5rhcKC1W2a5XSsp6Kjgbzy1NRII442+LnHoF6FUdfWutrqaxXCltb7xDabrHcKm1s5eeqY2N7QWBxDXPjc9sjWkjJZ064W5GWTssjN2PUVh1NQvrdP3iiucDHcj30sofyOxnDh3acdcEBZPYqnXS72G0WCt4nPs1fDXNofk3qqiB9NU1P6TEULo3d3OkLWtJGRznHQlZGlvdRbYtOWbUr436hubC2SOhiPqxJHHzzO6n2YmnDeYnu5v1lJClxM3UU9PV0clLWU8VRBKOWSGZgex48CD0K+vYAAdNk2Pl38s+KFQdDuuUOO9b+fPpK6L0TJBV09qpqqKmlnqoHwxSySytMnI5wAcAxjWgjoSThdX7r8TQxVEfqqmKOaMEODJWh4BHUHB3UNXLKc9h3P30HRreVuzfAeCJ1PVDnCkrPLdJ/ktirqknHqqaWTP7LCfwXOXobU5/MvVVwI6zV9PHn9mIu/wDvW/dXW673jQ11tNjqqSlr6ymfTR1FW1zo4g9pa52G9SQCceeFQ+BfDHUHCrTl1sV4rrXXQVNU2qgnozIHA8gYWua9o+qCCDuVD1LYtKnJb8ja6fBQgUlRy96QzvyF6TnDbU4HKMwtc7x9XVDP+DKuo3Dlkc3wJC1Lxf4NVPFi8WWd+pmWeltbJOQR0hmme97mknmLgAByNwMd8raFvhq6e1U8FfW/LqmOMNlqfVCL1rgOruQEhufAFQtS2ck4xW9Ho3VDq9VU2mOM505LR19RHfqVlcx1FSvqPk87D6lxlDAeRr2iMhx6ZY7Kvm6nqMgHGe+N1JWnYjfHRYoabsbNXnVUdthjvDqc0slZGOV80RIPLJjo/BaCC7JGxWWUbZQi4TfsoL2CRkZe0PfnlaSAXY74G6o1Rry9SxXG6af0bLdrHbpJYpqsVzIZqkxOLZTTQlp9YGlrgOZzOYtIbsSsQ5Jalvu1zpbJYay8V/rRS0kLqiYxROkcGNGXENb1OACengV6IKiGqpYqqmlZNBMxskcsbuZr2uGQ4HcEEHKoctfcrXqOPWdgoblqTTOoKSKWeloQJZaeUMHqp4o3uGY5IyGvaD0c1rsdXLK8OrRcLHoCC33CkNCG1FRJS0DpBI6ipnyudDTucCQSxhA6EgfNBIGVNsjlSu7FqPZSeyjZYDU+rrbpmlb64morZekFHEcveds+A8/sVVWrClFzm7JF0ISm9mKuz2X2/W7TtqfX3KYMb1DIx86R31Wjf8FTrHY7jq+9M1VquIspG9aG3O+aBs5w8N+vU+5eiyaSuF6vDNT62IkqR1prf/NwN7jmHj5fblXzCwxpzxclOqrQWkePe/svM0SnGgtmDvLe/svcbKR2Qdk2XpGQlRuiboAibqUBGyJsiE3HZEKboQERNkA2RNkwgCJuiAKr6o0XRahLa2CZ9BdYsGKsh6HI7B2O48+4VoUbKqtRhWi4VFdHdOpKnLai8zX9t1pc9P1zbNr2AwPJxDco25jlHicfvHxAV9iliqIGTQSMlieOZr2HIcPEFfG4W6hutA+iuNLHUQP7skGfiPA+YVFk0zqfR0j6rR1W6voObnfa6k5IH6vj8MH3rFevhcnecP8AyXPj9TTanW06svR+xb9Q2Gj1Jp6az1sk8McjmSsmp3BskMkbxJHIwkEBzXtaRkEdOoIWHt2naqwV1w1ZeLncNU3htJ6iLlpooXNgaecwwxMw3me7BcScuIaOgAC/Vh19ZbzP8jqfWWy4A8rqWrHKebwBPf44KtXittGvCtHapu6MtWjKEuurM01w7h0vVcT65lqkbcamMy3dl7pXSwVWJZSH0VxYcczml/sBw+bGPZaWZdaaLUWsjxNu2n4aK13u10Dqd09Wx5op6Qz8zhFynmZMWRhriQWEh7ehKvhyR1657+axlksVHYn176aSeWS4V8lwqZZnBznSPwMdh7LWta1o2DQrrlKg1ZI8kmuNHRap/N2TU9rZdfWCH5I6cBwkPaMnsHn6hPN5LPLTX5Nv9FwaruFjtC3GtudRHPStuLWsNBO+V7nCukmLstcC4SOBb6wPbgZ6FZLX2pLtp3WelmU12k+QWWmN0v7nHAqKUvjpOaTwAL5Zuv8AzR8FNiFUsrs2mmyoelta3XVPE26UNPb2U+nKS2w1FNPK0ieqfLK9rZcH+Tjc2J5a0jmc0hxwCAs1rbV9BoXR0uo7nTzz00U8EL2QDL/0kjWcwG/KCXEeDSubHamrX3FjULBXPV9hteprDYJ6sy199ke2higbz87GxmR0rj9GPA+duSAM9cfW7aosdjvtns9zrfU1l4mdBRx8jnc7gB84gYaMlrQTgFzmjuQhO0jMIsNf9U2rTTqFlxbXSzV8r4qaCho5KqWVzWF7gGRgnAaCcqLPqqy36irai2zzOfQktq6WenfBUU7uXmDXxSAOaS3qMjBHYlLDaV7Ga2Tqq1pfWDtV01NXUel79RWyqpm1VPcK+OGOOVrgC3DWyOflwORlo88L9a91BW6V4cXbUVvp6aeehibNy1PN6sM52h7ncvXDWlzsDvypYjaVrlkQg4ycgHdUO16nuldofUlxtWoLTqi50dNJJSR2y3yQQCUROcyMFz3et5nAdQ7y3VT+UWui0/pjU2mNc3K86kuNXRs5JLo6cXQSPYKiN9LzFkYYwyO9lrfVer2wQZscuoX678RdJ2S4VtFV1tXNNQAOrhRUM9S2hbyh3NO6NhEY5SHdTnHXGFYn8tdbHGkrHRtnizFVU5aS0Ob7L2Egg9wRkEdu619qXReorpxEu0NnvtXZrHf7TyXCqpIIpXipizEzHP8AM54pMEtGT6rGW9Crtp+jrLdpWgt1wZQMnpoGwFtAHiANYOVvIH+0BygdCTjtk90yEXJtplIt7tTUvGuxW7V0tJVintVcbbdqdnq/lry+n5xJF2ilbG0k8pLXAktxgtHtOhb/AEkdxs9i1kLdp+4TTTOp/kAlqqT1zi6VlPMXhrWuc55HMxxYXHGemL2QMhSPndEuSoLeea3W+jtVnpLVQQiGjpIWU8EQOQxjGhrR8AAvQcNYS4gAdSSegVf1DrOyacBjqZjUVZ6NpKfDpCfP6vxVbZa9X65/S36R9js5OW0UJ/Syt/W/0/YsNXGxjLo6S2pcFu5vca6eHbW1N7Mf5ot567trmpr7k+w6Iphca/GJKo/yMHnnsff296yGmdE09nqjdrpUG5XmU80lVJ1DCfqA/v7+5Zy02a22O3NorZSsgiHU4+c8+Lj3JXv3UUsJKUlVxDvLcty5d/eyZ10o7FJWXq/5wB7ohRbjMERB2QBN0U9zhAFCIgJRRsiAZRE3QBERANk+CDsiEgoiIQFGylNkJIU7qFKCxhb9payajgLLnSNdKBhs8fsyN9zt/cchVUWjXWkDzWSt/L9uH/JKk4kYP1ev7j8FsRFjrYKnUl0i6suKyf7+JdDETgtl5rgym2ziPZKmf5Fd45rNWjo6KraQ3P7X9oCt0U0NRA2anmZLE7q18bg5p+IXkudltN5h9Vc7fT1TcdDI3Lh7ndwqjJw4lttQanSOoa20yHr6l7vWRnyP+nKr2sVR1Smu7J+Wj80d2oT0ey/Ne5e+mewXxko6OaWWSWkgkfLH6mRz42uL2ZJ5HEjq3qeh6dT4qkfljiTYhi6WCmvULf56idyvx5gf5q+1NxS0960Q3Wmr7XNu2phJA+I6/cpX4lQTtUbi/wDmVvXT1DwdR5xW0u7MtNJZ6ChvNyutPG4VVxdE6pe55PN6tnIwAbADYbkndeLUunhqJtoifUMjhobnDcJY3s5xO2MPxH5ZLmnPXt5r70OptPXLAobzRSk/REoafsOCsqPablvtDxHVbIVYzzg7maVNrKSsa5s/C6PT+qNP19HcJK6O3TTukmrnZmbD8nfDS08eBj1cTZHDvk5Ljkkrx6l4d6r1VddR3R+oqW1y1TI6S2wCkbUephgeJYX+sJBY9036RwAOMMHXlW0vJB3Vm0yro42sUfUdLqqrn0VqKn08yruFunkqLhb4qyKLkMtI+JwZI88rgJHD3hezTVovMmsrxq3UNHTW+W4U1NQxW+Cf5QY4YTI7mlkADXPcZXdG9GtAGSSVbECXOtjO5q/hloO+aMjt9PVaf05D6imNLUXKC41E9TM0dW8rHRhjQcMyObAwcLYN7tNLf9MXGxVxeKa4UstJKWY5g2RhaSM7jOQvfsmD3IPvUN7xGCirHypYTS2+npPXSTeoiZEJJD7TuVoGTjpk4ycLzU9lstHdZ7nR2e309dUfy1VDTRsll/aeBzO+JStvdntwzXXWjp8bSTNB+zOVW6vifpWCUw0c1TcZtmUkJdn4nCz1cXRpduaXiXww9SfZi2XJHFrWFziA0d3E4AVBOpNfXpvLYtKNt8Tu1TcHYIHjg4/cU/MG83otk1fquqqmb0lJ+jj+3/QqPjZT+RTcu95L1z8kW/DqPzJJer9DK3niBpy0v9RHUur6onDYKMc5J8Ce371heTiHq2UCQs03a3dwCfXvH7/3K32jTdjsUYZa7dDA4fzmOZ597j1WVx1yoeGq1vnzsuEcvN6v0CrU6fy458X7afUrmn9FWHTp9dS0xqKw9XVdSeeQny2b8FYlKjZbKVKFKOzTVkUTqSm9qTuydkRFYcDdB3U7qEATZEQBFOyjdAMoiDshI2REQXCboiBDdERCBsiIhI3TCIgCbIiAKN0RAgM5U9URAOuE6oiAjrlfKopaasjMdXTQ1DD05ZWB4+8IihpNWZCdtCt13DrR1fkvs0cDvrUznR/cDj7ljP7ltDTu5rVqC9UJ2DJuYD9yIscvw/DSd3TV+7L6GhYqtHJSZJ0frSmGKHiBVOGwqIy78SpFl4nRjDNX0EnnJT/6qIuP6dS/tcl/1S9zr4ue9J+C9gbZxT5cfnJacjf1P+qo/I/FF/R2q7awfqQf6qIp/p8P1y/7mR8VL9MfJH5Oj9c1Q/v7iBO1p7iniLf7FP8AcwiqHc111Te647gy8o/FET+m0H2k3zbf1Y+Lq7nbkkZCj4a6PpHBzrW6pcPpVMrn/d0CsdFbbdb2clBQU1MP+xiDPvARFopYajS+XBLkiqdapPtSbPV1REV5wEREIG6IiAdcJ1REA3TdEUAfFAiKQEREA6oiISwiIhB//9k="
LOGO_URI = "data:image/jpeg;base64," + LOGO_B64
st.set_page_config(page_title="Jahitin ID - Custom made for you", page_icon=Image.open(io.BytesIO(base64.b64decode(LOGO_B64))), layout="wide")
_cfg = ".streamlit/config.toml"   # tema bawaan Streamlit (input, dropdown, dll); berlaku setelah restart
if not os.path.exists(_cfg) or "624341" not in open(_cfg, encoding="utf-8").read():
    os.makedirs(".streamlit", exist_ok=True)
    open(_cfg, "w", encoding="utf-8").write('[theme]\nbase = "light"\nprimaryColor = "#624341"\nbackgroundColor = "#f7f4ef"\nsecondaryBackgroundColor = "#ffffff"\ntextColor = "#2d2a2a"\n\n[server]\nenableStaticServing = true\n')
DB = "siapjahit.db"
MARUN = "#064E3B"       # Emerald
DENIM = "#14532D"       # Deep Green
TOSCA = "#10B981"       # Emerald Accent
KUNING = "#D4AF65"      # Gold # palet logo Jahitin ID: marun, hijau tua, hijau sage, emas
STATUS = ["Diterima", "Dipotong", "Dijahit", "Finishing", "Siap diambil", "Diambil"]   # sesuai swimlane: Diterima > Dipotong > Dijahit > Finishing > Siap diambil
BATAL = ["Dibatalkan", "Dioper ke teman", "Ditolak (penuh)"]
# Satu sumber aturan ukuran dipakai oleh seluruh menu agar hasilnya konsisten.
UKURAN_ATAS = [
    "Lingkar dada", "Lingkar pinggang", "Lingkar leher", "Lebar bahu",
    "Panjang baju", "Panjang lengan", "Lingkar lengan"
]
UKURAN_CELANA = [
    "Lingkar pinggang", "Lingkar pinggul", "Lingkar paha", "Lingkar lutut",
    "Lingkar bawah celana", "Panjang celana", "Tinggi pesak"
]
UKURAN_ROK = ["Lingkar pinggang", "Lingkar pinggul", "Panjang rok"]
UKURAN_GAMIS_DRESS = [
    "Lingkar dada", "Lingkar pinggang", "Lingkar pinggul", "Lebar bahu",
    "Panjang baju", "Panjang lengan"
]
UKURAN_KEBAYA = [
    "Lingkar dada", "Lingkar pinggang", "Lingkar pinggul", "Lebar bahu",
    "Panjang kebaya", "Panjang lengan"
]
UKURAN_BLAZER_JAS = [
    "Lingkar dada", "Lingkar pinggang", "Lingkar pinggul", "Lebar bahu",
    "Panjang jas", "Panjang lengan"
]
UKURAN_JAKET_OUTER = [
    "Lingkar dada", "Lingkar pinggang", "Lebar bahu", "Panjang badan",
    "Panjang lengan", "Lingkar lengan"
]
PEMETAAN_UKURAN = {
    "Kemeja": UKURAN_ATAS, "Blouse": UKURAN_ATAS,
    "Baju koko": UKURAN_ATAS, "Tunik": UKURAN_ATAS,
    "Celana panjang": UKURAN_CELANA, "Celana pendek": UKURAN_CELANA,
    "Rok": UKURAN_ROK, "Gamis": UKURAN_GAMIS_DRESS,
    "Dress": UKURAN_GAMIS_DRESS, "Kebaya": UKURAN_KEBAYA,
    "Blazer": UKURAN_BLAZER_JAS, "Jas": UKURAN_BLAZER_JAS,
    "Jaket": UKURAN_JAKET_OUTER, "Outer": UKURAN_JAKET_OUTER,
}
PAKAIAN = list(PEMETAAN_UKURAN) + ["Seragam"]
JENIS_BAWAHAN_SERAGAM = ["Celana panjang", "Celana pendek", "Rok"]
WARNA_STATUS = [KUNING, DENIM, MARUN, TOSCA, "#2f7d4f"]   # warna kolom Papan Kerja
BACKUP_HARI, BACKUP_MAKS = 7, 10   # backup berkala otomatis tiap 7 hari, simpan 10 salinan terakhir
JENIS_LAPOR = ["Reset password pelanggan", "Nonaktifkan akun pelanggan", "Aktifkan kembali akun", "Kendala teknis", "Permintaan lain"]

JENIS_AKUN = JENIS_LAPOR[:3]

FASE = {
    "Ringkasan": "Pantau aktivitas dan pengingat pembayaran",
    "Papan Kerja": "Kelola proses pengerjaan pesanan",
    "Dashboard": "Pantau perkembangan usaha jahit",
    "Pelanggan & Ukuran": "Kelola data pelanggan dan ukuran badan",
    "Pesanan": "Catat dan kelola pesanan pelanggan",
    "Pembayaran & Nota": "Kelola pembayaran dan nota transaksi",
    "Belum Lunas": "Pantau tagihan yang belum diselesaikan",
    "Lapor ke Admin": "Sampaikan kendala dan permintaan bantuan",
    "Ukuran saya": "Kelola data ukuran tubuh",
    "Pesanan & Nota": "Lihat pesanan dan riwayat pembayaran",
    "Akun": "Kelola informasi akun",
    "Akun Saya": "Atur informasi dan keamanan akun",
    "Panduan Penggunaan": "Petunjuk penggunaan aplikasi sesuai peran Anda",
    "Backup & Restore": "Kelola cadangan data aplikasi",
    "Laporan": "Pantau laporan dan aktivitas usaha",
    "Log": "Lihat riwayat aktivitas akun"
}
DEMO_LOGIN = True     # True = akses cepat akun uji tetap tersedia untuk demonstrasi dan pengujian otomatisasi.
KAPASITAS = 12        # wawancara: kerja bersamaan 10-12 pesanan
LONJAKAN = 5          # cm; selisih ukuran baru vs lama yang perlu dikonfirmasi (kasus 76 ditulis 70)
WA_ADMIN = "https://wa.me/6281350093431"  # nomor WhatsApp admin Jahitin ID

# ---------- Gambar latar ----------
def _svg_latar():
    """Ilustrasi perlengkapan jahit (dipakai kalau tidak ada foto static/latar.jpg)."""
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">',
         '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#eadfd8"/><stop offset="1" stop-color="#cbbab2"/></linearGradient></defs>',
         '<rect width="1600" height="900" fill="url(#g)"/>',
         '<path d="M0 560 C260 470 520 680 820 590 S1360 470 1600 580 V900 H0Z" fill="#624341" fill-opacity=".42"/>',
         '<path d="M0 690 C300 610 560 790 900 700 S1400 620 1600 720 V900 H0Z" fill="#1f4a42" fill-opacity=".36"/>',
         '<path d="M0 790 C320 740 620 860 980 800 S1440 750 1600 810 V900 H0Z" fill="#4a8a79" fill-opacity=".32"/>']
    t = '<g transform="rotate(-9 800 200)"><rect x="-150" y="150" width="1900" height="80" fill="#d9b565"/>'
    for i in range(0, 1900, 22):
        t += f'<line x1="{-150 + i}" y1="150" x2="{-150 + i}" y2="{150 + (30 if i % 110 == 0 else 16)}" stroke="#5a3b12" stroke-width="2.5"/>'
    s.append(t + '</g>')
    for x, y, c in [(110, 300, "#624341"), (1330, 120, "#1f4a42"), (700, 470, "#4a8a79"), (1440, 560, "#b8893a")]:   # gulungan benang
        s.append(f'<g transform="translate({x},{y}) rotate(-8)"><rect x="0" y="36" width="120" height="150" rx="10" fill="{c}"/>'
                 + "".join(f'<line x1="0" y1="{48 + k * 22}" x2="120" y2="{48 + k * 22}" stroke="#fff" stroke-opacity=".28" stroke-width="3"/>' for k in range(6))
                 + '<rect x="-16" y="14" width="152" height="26" rx="12" fill="#ead9bd"/><rect x="-16" y="182" width="152" height="26" rx="12" fill="#ead9bd"/></g>')
    for x, y in [(1150, 430), (1240, 500), (380, 560), (900, 330)]:   # kancing
        s.append(f'<g transform="translate({x},{y})"><circle r="44" fill="#f4eadb" stroke="#c4b095" stroke-width="5"/>'
                 + "".join(f'<circle cx="{dx}" cy="{dy}" r="6" fill="#8a7a66"/>' for dx, dy in [(-12, -12), (12, -12), (-12, 12), (12, 12)]) + '</g>')
    s.append('<g transform="translate(980,250) rotate(-22)"><path d="M0 0 L210 -70 L216 -58 L24 26Z" fill="#aab2ba"/><path d="M0 0 L210 70 L216 58 L24 -26Z" fill="#c4cbd2"/>'
             '<circle cx="-30" cy="-34" r="32" fill="none" stroke="#4a3f40" stroke-width="12"/><circle cx="-30" cy="34" r="32" fill="none" stroke="#4a3f40" stroke-width="12"/></g>')
    s.append('<path d="M240 420 C420 300 520 520 700 400 S1000 330 1180 470" fill="none" stroke="#624341" stroke-width="6" stroke-linecap="round"/>')
    s.append('</svg>')
    return "".join(s)

def latar():
    d = os.path.dirname(os.path.abspath(__file__))
    for f in ("latar.jpg", "latar.jpeg", "latar.png", "latar.webp"):
        if os.path.exists(os.path.join(d, "static", f)): return f"/app/static/{f}"
    return "data:image/svg+xml;base64," + base64.b64encode(_svg_latar().encode()).decode()

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Lato:wght@400;700;900&family=Cormorant+Garamond:wght@600;700&display=swap');
@property --n{syntax:'<integer>';initial-value:0;inherits:false}
@keyframes naik{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@keyframes hitung{from{--n:0}}
@keyframes isi{from{width:0}}
@keyframes denyut{0%{box-shadow:0 0 0 0 rgba(98,67,65,.5)}70%{box-shadow:0 0 0 9px rgba(98,67,65,0)}100%{box-shadow:0 0 0 0 rgba(98,67,65,0)}}

.stApp{isolation:isolate;font-family:'Lato',system-ui,sans-serif;color:#2d2a2a;background:#f4efe9;}
.stApp::before{content:"";position:fixed;inset:-20px;z-index:-1;pointer-events:none;background:url(__BG__) center/cover no-repeat;filter:blur(5px) saturate(.95);}
.stApp::after{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;background:linear-gradient(rgba(248,243,240,.74),rgba(248,243,240,.86));}
[data-testid="stAppViewContainer"],[data-testid="stMain"],.main{background:transparent !important;}
h1,h2,h3,h4{color:#2e1f1e;font-weight:700;}
header[data-testid="stHeader"]{background:rgba(255,255,255,.9);backdrop-filter:blur(8px);height:52px;border-bottom:1px solid rgba(0,0,0,.08);}
[data-testid="stAppDeployButton"],#MainMenu{display:none;}
.block-container{max-width:1240px;padding-top:4.2rem;}
.element-container{animation:naik .35s ease both;}

/* bilah atas & judul halaman */
.usr{position:fixed;top:0;right:74px;height:52px;display:flex;align-items:center;gap:9px;z-index:1000000;font-size:13px;color:#2e1f1e;}
.usr .av{width:30px;height:30px;border-radius:50%;background:#624341;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;}
.pt{font-size:19px;font-weight:700;letter-spacing:.04em;color:#5b4a4f;margin:4px 0 16px;text-transform:uppercase;}
.pt small{display:block;font-size:12px;font-weight:400;letter-spacing:.02em;color:#8a7a7e;text-transform:none;margin-top:2px;}

/* kartu angka berwarna */
.mk-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin:4px 0 18px;}
.sc{border-radius:4px;overflow:hidden;background:#fff;box-shadow:0 1px 4px rgba(0,0,0,.18);animation:naik .5s ease both;transition:transform .2s,box-shadow .2s;}
.sc:hover{transform:translateY(-2px);box-shadow:0 6px 16px rgba(0,0,0,.2);}
.sc .top{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:16px 18px;background:var(--c);color:#fff;}
.sc .top svg{width:62px;height:62px;flex:none;opacity:.95;}
.sc .r{text-align:right;min-width:0;} .sc .n{font-size:24px;font-weight:900;line-height:1.1;font-variant-numeric:tabular-nums;} .sc .t{font-size:14px;font-weight:700;margin-top:3px;}
.sc .bt{display:flex;justify-content:space-between;align-items:center;padding:12px 18px;font-size:13px;color:#4a302e;}
.sc .bt svg{width:18px;height:18px;flex:none;}
.ang{--n:0;display:inline-block;animation:hitung 1s ease-out forwards;} .ang::after{counter-reset:n var(--n);content:counter(n);}

/* progress bar */
.bar{background:rgba(0,0,0,.09);border-radius:99px;height:9px;overflow:hidden;margin:4px 0 16px;}
.bar i{display:block;height:100%;border-radius:99px;background:var(--c);animation:isi 1.1s ease-out both;}

/* stepper status */
.stp{display:flex;gap:6px;margin:8px 0 14px;}
.stp .st{flex:1;text-align:center;position:relative;}
.stp .st span{position:relative;z-index:1;display:inline-flex;width:30px;height:30px;border-radius:50%;background:#fff;border:2px solid #d8cfcb;align-items:center;justify-content:center;font-weight:700;font-size:13px;color:#8a7a7e;}
.stp .st::before{content:"";position:absolute;top:14px;left:-50%;width:100%;height:3px;background:#d8cfcb;}
.stp .st:first-child::before{display:none;}
.stp .st.done span{background:#4a8a79;border-color:#4a8a79;color:#fff;} .stp .st.done::before{background:#4a8a79;}
.stp .st.now span{background:#624341;border-color:#624341;color:#fff;animation:denyut 1.8s infinite;}
.stp .st small{display:block;font-size:11px;margin-top:5px;color:#6b5a5f;}

/* komponen bawaan Streamlit */
div[data-testid="stMetric"]{background:#fff;border:1px solid #e6dcd8;border-radius:4px;padding:12px;}
div[data-testid="stExpander"]{border-radius:4px;border:1px solid #e3d8d3;background:rgba(255,255,255,.92);}
div[data-testid="stForm"]{border:1px solid #e3d8d3;border-radius:4px;background:rgba(255,255,255,.92);}
div[data-testid="stVerticalBlockBorderWrapper"]:has(> div > div[data-testid="stVerticalBlock"] .ctitle){background:#fff;border-radius:4px;box-shadow:0 1px 4px rgba(0,0,0,.15);}
.ctitle{font-size:14px;font-weight:700;color:#4a3a3a;}
div[data-testid="stDataFrame"]{border-radius:4px;overflow:hidden;}
button[data-baseweb="tab"]{font-weight:700;}

/* sidebar */
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#33201f,#4a302e);}
section[data-testid="stSidebar"] :is(h1,h2,h3,p,label,span,div,small){color:#f6efe6;}
.brand{display:flex;align-items:center;gap:11px;margin:4px 0 14px;}
.brand .lg{width:48px;height:48px;box-shadow:0 4px 12px rgba(0,0,0,.35);}
.brand b{display:block;font-size:16px;letter-spacing:.06em;text-transform:uppercase;color:#fff;}
.brand small{color:#eadfd2;font-size:11px;}
.nv{font-size:11px;letter-spacing:.12em;color:#d8c7b5;margin:10px 0 6px;}
section[data-testid="stSidebar"] div[role="radiogroup"] label{padding:9px 14px;border-radius:5px;margin-bottom:3px;transition:background .2s;}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover{background:rgba(255,255,255,.1);}
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked){background:#d2a94f;box-shadow:0 3px 10px rgba(0,0,0,.25);}
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) *{color:#2e1f1e !important;font-weight:700;}
section[data-testid="stSidebar"] div[role="radiogroup"] label>div:first-child,section[data-testid="stSidebar"] div[role="radiogroup"] label>span:first-child{display:none;}
section[data-testid="stSidebar"] .stButton>button{background:transparent;color:#fff;border:1px solid rgba(255,255,255,.4);}
section[data-testid="stSidebar"] .stButton>button:hover{background:rgba(255,255,255,.14);border-color:#d2a94f;color:#d2a94f;}

/* tombol */
.stButton>button,.stDownloadButton>button,.stFormSubmitButton>button,.stLinkButton>a{border-radius:4px;transition:all .2s;}
.stButton>button:hover,.stDownloadButton>button:hover,.stFormSubmitButton>button:hover,.stLinkButton>a:hover{border-color:#624341;color:#624341;}
button[data-testid="stBaseButton-primary"],button[data-testid="stBaseButton-primaryFormSubmit"],button[kind="primary"],button[kind="primaryFormSubmit"]{background:#624341;border:0;color:#fff;font-weight:700;}
button[data-testid="stBaseButton-primary"] *,button[data-testid="stBaseButton-primaryFormSubmit"] *,button[kind="primary"] *,button[kind="primaryFormSubmit"] *{color:#fff;}
button[data-testid="stBaseButton-primary"]:hover,button[data-testid="stBaseButton-primaryFormSubmit"]:hover,button[kind="primary"]:hover,button[kind="primaryFormSubmit"]:hover{background:#4a302e;color:#fff;}

/* nota, info, daftar */
.nota{background:#fff;border:2px dashed #c8ad8a;border-radius:4px;padding:16px;animation:naik .4s both;font-variant-numeric:tabular-nums;}
.nota h4{margin-top:0;}
.sol{display:flex;gap:14px;align-items:center;padding:16px 18px;margin-bottom:8px;border-radius:4px;background:var(--c);color:#fff;box-shadow:0 1px 4px rgba(0,0,0,.18);animation:naik .5s both;}
.sol b.n{font-size:28px;font-weight:900;opacity:.9;} .sol small{color:#fff;opacity:.92;} .sol b{color:#fff;}
.kartu{background:#fff;border:1px solid #e6dcd8;border-left:4px solid #624341;border-radius:4px;padding:10px 14px;margin-bottom:6px;animation:naik .4s ease both;transition:all .2s;}
.kartu:hover{transform:translateX(3px);box-shadow:0 3px 10px rgba(0,0,0,.1);}

/* identitas Jahitin ID: logo, huruf serif seperti logo, kolom papan kerja, lonceng notifikasi */
.lgi{display:inline-block;flex:none;background:url(__LOGO__) center/cover no-repeat;border-radius:50%;}
h1,h2,h3,h4,.pt,.brand b,.hero h1,.nota .kop b{font-family:'Cormorant Garamond',Georgia,serif;}
.pt{font-size:26px;letter-spacing:.08em;}
.hero{text-align:center;margin:2px auto 20px;}
.hero .lgi{width:176px;height:176px;box-shadow:0 8px 28px rgba(51,32,31,.28);animation:naik .6s ease both;}
.hero h1{font-size:38px;letter-spacing:.16em;margin:12px 0 0;color:#624341;text-transform:uppercase;font-weight:700;}
.hero p{letter-spacing:.3em;font-size:12px;color:#1f4a42;text-transform:uppercase;margin:2px 0 4px;font-weight:700;}
.hero small{color:#8a7a7e;}
.kol{display:flex;justify-content:space-between;align-items:center;padding:8px 12px;border-radius:4px;background:var(--c);color:#fff;font-weight:700;margin-bottom:8px;}
.nota .kop{display:flex;gap:10px;align-items:center;margin-bottom:6px;} .nota .kop .lgi{width:46px;height:46px;} .nota .kop b{font-size:20px;color:#624341;}
.usr .bel{background:#d2a94f;color:#33201f;border-radius:99px;padding:1px 9px;font-weight:700;font-size:12px;}
@media (prefers-reduced-motion:reduce){*{animation:none !important;transition:none !important;}}
</style>"""
st.markdown(CSS.replace("__BG__", latar()).replace("__LOGO__", LOGO_URI), unsafe_allow_html=True)

# ---------- Database ----------
def db():
    c = sqlite3.connect(DB, timeout=20)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA busy_timeout=20000")
    c.execute("PRAGMA foreign_keys=ON")
    return c
def q(sql, a=()):
    with closing(db()) as c: return [dict(r) for r in c.execute(sql, a).fetchall()]   # koneksi ditutup (penting di Windows)
def run(sql, a=()):
    with closing(db()) as c, c: return c.execute(sql, a).lastrowid
def hp(pw): return hashlib.sha256(("siapjahit" + pw).encode()).hexdigest()

def normalisasi_hp_login(value):
    """Samakan format nomor HP Indonesia dan simpan sebagai digit internasional 62."""
    digits = re.sub(r"\D", "", str(value or ""))
    if digits.startswith("0062"):
        digits = digits[2:]
    if digits.startswith("0"):
        digits = "62" + digits[1:]
    elif digits.startswith("8"):
        digits = "62" + digits
    return digits
def catat(aksi, aktor=None):
    run("INSERT INTO log(waktu,aktor,aksi) VALUES(?,?,?)",
        (datetime.now().strftime("%Y-%m-%d %H:%M"), aktor or st.session_state.get("user", {}).get("username", "-"), aksi))

# ---------- Notifikasi, pesan kilat, backup ----------
def notif(uid, pesan):
    """Notifikasi dalam aplikasi (lonceng) untuk satu pengguna."""
    run("INSERT INTO notif(user_id,pesan,tgl,dibaca) VALUES(?,?,?,0)", (uid, pesan, datetime.now().strftime("%Y-%m-%d %H:%M")))
def notif_role(role, pesan):
    for r in q("SELECT id FROM users WHERE role=? AND aktif=1", (role,)): notif(r["id"], pesan)
def flash(pesan, jenis="success"):
    """Pesan yang tetap tampil setelah st.rerun()."""
    st.session_state.setdefault("_flash", []).append((jenis, pesan))
def tampil_flash():
    for jenis, p in st.session_state.pop("_flash", []):
        {"success": st.success, "info": st.info, "warning": st.warning, "error": st.error}[jenis](p); st.toast(p)
    if st.session_state.pop("_balon", False): st.balloons()
def daftar_backup(): return sorted(glob.glob("backup_*.db"), key=os.path.getmtime, reverse=True)
def buat_backup(label="manual", aktor=None):
    f = f"backup_{datetime.now():%Y%m%d_%H%M%S}.db"
    s, d = sqlite3.connect(DB), sqlite3.connect(f)
    try: s.backup(d)
    finally: d.close(); s.close()
    catat(f"backup {label} {f}", aktor); return f
def backup_berkala():
    """Langkah 42: backup otomatis bila salinan terakhir sudah lebih dari BACKUP_HARI hari."""
    fs = daftar_backup()
    if not fs or (datetime.now() - datetime.fromtimestamp(os.path.getmtime(fs[0]))).days >= BACKUP_HARI:
        buat_backup("berkala", "sistem")
        for lama in daftar_backup()[BACKUP_MAKS:]: os.remove(lama)

def init():
    with closing(db()) as c, c:
        try:
            c.execute("PRAGMA journal_mode=WAL")
        except sqlite3.DatabaseError:
            pass
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE, nama TEXT, hp TEXT, pw TEXT, role TEXT, aktif INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS auth_phone_aliases(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            phone TEXT NOT NULL,
            UNIQUE(user_id, phone)
        );
        CREATE TABLE IF NOT EXISTS ukuran(id INTEGER PRIMARY KEY, pelanggan_id INT, jenis TEXT, data TEXT, diisi_oleh TEXT, diperiksa INT, tgl TEXT);
        CREATE TABLE IF NOT EXISTS pesanan(id INTEGER PRIMARY KEY, pelanggan_id INT, jenis TEXT, catatan TEXT, tgl_selesai TEXT, status TEXT, total INT);
        CREATE TABLE IF NOT EXISTS bayar(id INTEGER PRIMARY KEY, pesanan_id INT, jumlah INT, tipe TEXT, tgl TEXT);
        CREATE TABLE IF NOT EXISTS log(id INTEGER PRIMARY KEY, waktu TEXT, aktor TEXT, aksi TEXT);
        CREATE TABLE IF NOT EXISTS laporan(id INTEGER PRIMARY KEY, dari TEXT, pesan TEXT, tgl TEXT);
        CREATE TABLE IF NOT EXISTS notif(id INTEGER PRIMARY KEY, user_id INT, pesan TEXT, tgl TEXT, dibaca INT DEFAULT 0);
        CREATE TABLE IF NOT EXISTS chat_messages(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            recipient_id INTEGER NOT NULL,
            order_id INTEGER,
            body TEXT NOT NULL,
            created_at TEXT NOT NULL,
            read_at TEXT,
            thread_key TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_chat_pair_time
            ON chat_messages(sender_id, recipient_id, created_at);
        CREATE INDEX IF NOT EXISTS idx_chat_recipient_time
            ON chat_messages(recipient_id, created_at);
        """)
        try:
            c.execute("ALTER TABLE chat_messages ADD COLUMN thread_key TEXT")
        except sqlite3.OperationalError:
            pass
        c.execute("CREATE INDEX IF NOT EXISTS idx_chat_thread ON chat_messages(thread_key, created_at)")
        c.executescript("""

        """)
        # Tabel tambahan untuk fitur operasional. Data lama tidak dihapus;
        # seluruh perubahan dilakukan secara aditif agar database tetap kompatibel.
        c.executescript("""
        CREATE TABLE IF NOT EXISTS auth_sessions(
            id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, token_hash TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL, expires_at TEXT NOT NULL, revoked INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS biaya_produksi(
            id INTEGER PRIMARY KEY, pesanan_id INTEGER NOT NULL, jenis_biaya TEXT, item TEXT NOT NULL,
            qty REAL DEFAULT 1, satuan TEXT DEFAULT 'pcs', harga_satuan INTEGER DEFAULT 0,
            total INTEGER DEFAULT 0, tahap TEXT DEFAULT 'Aktual', sumber_bahan TEXT DEFAULT 'Penjahit',
            tanggal TEXT, catatan TEXT, bukti BLOB, dibuat_oleh INTEGER, dibuat_pada TEXT
        );
        CREATE TABLE IF NOT EXISTS perubahan_harga(
            id INTEGER PRIMARY KEY, pesanan_id INTEGER NOT NULL, harga_lama INTEGER NOT NULL,
            tambahan INTEGER NOT NULL, harga_baru INTEGER NOT NULL, alasan TEXT,
            metode_persetujuan TEXT DEFAULT 'WhatsApp', status_persetujuan TEXT DEFAULT 'Menunggu',
            waktu_persetujuan TEXT, bukti_persetujuan TEXT, dicatat_oleh INTEGER, dibuat_pada TEXT
        );
        CREATE TABLE IF NOT EXISTS pengajuan_revisi(
            id INTEGER PRIMARY KEY, pesanan_id INTEGER NOT NULL, pelanggan_id INTEGER, penjahit_id INTEGER,
            keluhan TEXT NOT NULL, bagian TEXT, diajukan_pada TEXT NOT NULL, tenggat TEXT,
            status TEXT DEFAULT 'Menunggu', catatan_penjahit TEXT, selesai_pada TEXT
        );
        CREATE TABLE IF NOT EXISTS perubahan_ukuran(
            id INTEGER PRIMARY KEY, pesanan_id INTEGER NOT NULL, pelanggan_id INTEGER, penjahit_id INTEGER,
            ukuran_lama TEXT, ukuran_baru TEXT NOT NULL, diajukan_pada TEXT NOT NULL,
            status TEXT DEFAULT 'Menunggu pemeriksaan', catatan_penjahit TEXT, diputuskan_pada TEXT
        );
        CREATE TABLE IF NOT EXISTS perubahan_tenggat(
            id INTEGER PRIMARY KEY, pesanan_id INTEGER NOT NULL, penjahit_id INTEGER, pelanggan_id INTEGER,
            target_awal TEXT, alasan TEXT NOT NULL, status TEXT DEFAULT 'Menunggu keputusan pelanggan',
            tanggal_baru TEXT, dibuat_pada TEXT, diputuskan_pada TEXT
        );
        CREATE TABLE IF NOT EXISTS pembatalan(
            id INTEGER PRIMARY KEY, pesanan_id INTEGER NOT NULL, pemohon TEXT, alasan TEXT,
            status TEXT DEFAULT 'Menunggu', biaya_disetujui INTEGER DEFAULT 0, catatan TEXT,
            dibuat_pada TEXT, diputuskan_pada TEXT
        );
        CREATE TABLE IF NOT EXISTS refund(
            id INTEGER PRIMARY KEY, pesanan_id INTEGER NOT NULL, jumlah INTEGER NOT NULL,
            metode TEXT, tanggal TEXT, referensi TEXT, catatan TEXT, dicatat_oleh INTEGER, dibuat_pada TEXT
        );
        CREATE TABLE IF NOT EXISTS admin_pengaturan(
            kunci TEXT PRIMARY KEY, nilai TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS admin_pengeluaran(
            id INTEGER PRIMARY KEY, kategori TEXT NOT NULL, penyedia TEXT,
            jumlah INTEGER NOT NULL CHECK(jumlah >= 0), periode TEXT,
            tanggal TEXT NOT NULL, keterangan TEXT, dibuat_oleh TEXT
        );
        """)
        # Migrasi keuangan hanya berjalan sekali. Fee awal mengikuti keputusan
        # pengelola (10%); pengaturan yang sudah diubah setelah migrasi tidak ditimpa.
        migrasi_fee = c.execute(
            "SELECT nilai FROM admin_pengaturan WHERE kunci='migrasi_keuangan_v1'"
        ).fetchone()
        if not migrasi_fee:
            fee_lama = c.execute(
                "SELECT nilai FROM admin_pengaturan WHERE kunci='fee_admin_persen'"
            ).fetchone()
            if not fee_lama or str(fee_lama[0]).strip() in ('', '0', '0.0'):
                c.execute(
                    "INSERT INTO admin_pengaturan(kunci,nilai) VALUES('fee_admin_persen','10') "
                    "ON CONFLICT(kunci) DO UPDATE SET nilai='10'"
                )
            c.execute(
                "INSERT OR IGNORE INTO admin_pengaturan(kunci,nilai) "
                "VALUES('migrasi_keuangan_v1','selesai')"
            )
        c.execute(
            "INSERT OR IGNORE INTO admin_pengaturan(kunci,nilai) "
            "VALUES('fee_admin_persen','10')"
        )
        for tbl, col in [("pesanan", "bahan_siap INT DEFAULT 1"), ("pesanan", "dibuat TEXT"), ("pesanan", "selesai_real TEXT"),
                         ("pesanan", "foto BLOB"), ("pesanan", "penjahit_id INT"), ("pesanan", "dp_wajib INT DEFAULT 0"),
                         ("pesanan", "ukuran_confirmed INT DEFAULT 0"), ("pesanan", "tanggal_siap TEXT"),
                         ("pesanan", "pengingat_ambil_pada TEXT"), ("pesanan", "metode_serah TEXT"),
                         ("pesanan", "tanggal_diterima TEXT"), ("pesanan", "tanggal_kirim TEXT"),
                         ("pesanan", "estimasi_awal TEXT"), ("pesanan", "alasan_terlambat TEXT"),
                         ("bayar", "metode TEXT"), ("bayar", "status TEXT DEFAULT 'Terverifikasi'"),
                         ("bayar", "dicatat_oleh INTEGER"), ("bayar", "referensi TEXT"), ("bayar", "catatan TEXT"),
                         ("laporan", "jenis TEXT"), ("laporan", "target INT"),
                         ("laporan", "balasan TEXT"), ("laporan", "tgl_balas TEXT"), ("laporan", "status TEXT")]:
            try: c.execute(f"ALTER TABLE {tbl} ADD COLUMN {col}")
            except sqlite3.OperationalError: pass
        c.execute("UPDATE pesanan SET status='Siap diambil' WHERE status='Selesai'")   # data versi lama
        c.execute("UPDATE pesanan SET status='Diterima' WHERE status='Baru'")           # nama status mengikuti swimlane
        # Akun demonstrasi Jahitin ID terbaru. Akun dibuat/diperbarui secara
        # idempoten agar login otomatis dan pengujian lintas-role selalu siap.
        # Nomor HP disimpan sebagai digit internasional 62 tanpa tanda +.
        akun_default = [
            ("admin", "Admin Jahitin ID", "6281350093431", "AdminJahit26!", "admin"),
            ("naura", "Naura Khayla", "6281276758918", "NauraJahit26!", "penjahit"),
            ("anya", "Anya Clarisse", "6285859806867", "AnyaJahit26!", "pelanggan"),
        ]
        akun_ids = {}
        for username_demo, nama_demo, hp_demo, pw_demo, role_demo in akun_default:
            # Cocokkan akun demonstrasi hanya melalui username, bukan nomor HP.
            # Nomor HP boleh dipakai bersama oleh akun dengan role berbeda.
            ada = c.execute(
                "SELECT id FROM users WHERE LOWER(TRIM(username))=LOWER(?) LIMIT 1",
                (username_demo,)
            ).fetchone()
            if ada:
                uid_demo = int(ada[0])
                c.execute(
                    "UPDATE users SET nama=?,hp=?,pw=?,role=?,aktif=1 WHERE id=?",
                    (nama_demo, hp_demo, hp(pw_demo), role_demo, uid_demo)
                )
            else:
                cur = c.execute(
                    "INSERT INTO users(username,nama,hp,pw,role,aktif) VALUES(?,?,?,?,?,1)",
                    (username_demo, nama_demo, hp_demo, hp(pw_demo), role_demo)
                )
                uid_demo = int(cur.lastrowid)
            akun_ids[role_demo] = uid_demo

        # Nomor pelanggan Anya juga menjadi alias login lintas-role untuk akun
        # demo. Nomor kontak asli admin/penjahit pada kolom users.hp tidak diubah.
        nomor_login_bersama = "6285859806867"
        for uid_demo in akun_ids.values():
            c.execute(
                "INSERT OR IGNORE INTO auth_phone_aliases(user_id,phone) VALUES(?,?)",
                (uid_demo, nomor_login_bersama)
            )

        # Nonaktifkan akun contoh lama agar tidak membingungkan saat demo.
        # Jika akun lama sudah memiliki pesanan/chat, riwayatnya tetap dipertahankan.
        for old_username, old_role in [("penjahit", "penjahit"), ("081234567890", "pelanggan")]:
            old = c.execute(
                "SELECT id FROM users WHERE LOWER(TRIM(username))=LOWER(?) AND LOWER(TRIM(role))=?",
                (old_username, old_role)
            ).fetchone()
            if old:
                old_id = int(old[0])
                ada_riwayat = c.execute(
                    "SELECT 1 FROM pesanan WHERE pelanggan_id=? OR penjahit_id=? LIMIT 1",
                    (old_id, old_id)
                ).fetchone()
                ada_chat = c.execute(
                    "SELECT 1 FROM chat_messages WHERE sender_id=? OR recipient_id=? LIMIT 1",
                    (old_id, old_id)
                ).fetchone()
                # Akun lama tidak dihapus, termasuk bila belum memiliki riwayat.
                # Jika masih punya pesanan/chat, tetap dipertahankan dan dinonaktifkan
                # agar tidak mengganggu akun demonstrasi yang baru.
                if ada_riwayat or ada_chat:
                    c.execute("UPDATE users SET aktif=0 WHERE id=?", (old_id,))

        # Satu pesanan uji khusus menghubungkan Anya dan Naura untuk simulasi
        # komunikasi dua arah. Marker membuatnya tidak terduplikasi saat restart.
        demo_marker = "DEMO_AUTOMATION_JAHITIN_ID_V1"
        ada_pesanan_demo = c.execute(
            "SELECT id FROM pesanan WHERE catatan=? LIMIT 1", (demo_marker,)
        ).fetchone()
        if not ada_pesanan_demo:
            c.execute(
                "INSERT INTO pesanan(pelanggan_id,jenis,catatan,tgl_selesai,status,total,penjahit_id,dibuat) "
                "VALUES(?,?,?,?,?,?,?,?)",
                (akun_ids["pelanggan"], "Blouse", demo_marker,
                 (date.today()+timedelta(days=14)).isoformat(), "Diterima", 150000,
                 akun_ids["penjahit"], datetime.now().isoformat(timespec="seconds"))
            )
init()

def _qp_get(key, default=None):
    try:
        return st.query_params.get(key, default)
    except Exception:
        return default

def _qp_set(**kwargs):
    try:
        for k, v in kwargs.items():
            if v is None or v == "":
                st.query_params.pop(k, None)
            else:
                st.query_params[k] = str(v)
    except Exception:
        pass

def buat_sesi(user_id):
    """Sesi persisten untuk demo: token acak disimpan sebagai hash dan kedaluwarsa 14 hari."""
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    sekarang = datetime.now()
    run("INSERT INTO auth_sessions(user_id,token_hash,created_at,expires_at,revoked) VALUES(?,?,?,?,0)",
        (user_id, token_hash, sekarang.isoformat(timespec="seconds"), (sekarang + timedelta(days=14)).isoformat(timespec="seconds")))
    _qp_set(sid=token)
    st.session_state["_session_token"] = token

def pulihkan_sesi():
    """Pulihkan login setelah browser refresh menggunakan token sesi yang tersimpan."""
    if "user" in st.session_state:
        return
    token = _qp_get("sid")
    if not token:
        return
    token_hash = hashlib.sha256(str(token).encode()).hexdigest()
    sesi = q("SELECT u.*,s.token_hash AS session_token_hash FROM auth_sessions s JOIN users u ON u.id=s.user_id WHERE s.token_hash=? AND s.revoked=0 AND s.expires_at>? AND u.aktif=1 LIMIT 1",
             (token_hash, datetime.now().isoformat(timespec="seconds")))
    if sesi:
        st.session_state.user = dict(sesi[0])
        st.session_state["_session_token"] = str(token)
    else:
        _qp_set(sid=None)

def tutup_sesi():
    token = st.session_state.get("_session_token") or _qp_get("sid")
    if token:
        token_hash = hashlib.sha256(str(token).encode()).hexdigest()
        run("UPDATE auth_sessions SET revoked=1 WHERE token_hash=?", (token_hash,))
    st.session_state.pop("_session_token", None)
    _qp_set(sid=None, page=None)

pulihkan_sesi()
try: backup_berkala()
except Exception as e: st.session_state["_err_backup"] = f"{type(e).__name__}: {e}"

rp = lambda x: "Rp " + f"{int(x):,}".replace(",", ".")
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
def tgl_id(d=None):
    d = d or date.today(); return f"{HARI[d.weekday()]}, {d.day} {BULAN[d.month - 1]} {d.year}"

# ---------- Komponen tampilan ----------
ICO = {"keranjang": '<circle cx="9" cy="21" r="1.2"/><circle cx="20" cy="21" r="1.2"/><path d="M1 2h4l2.7 13.4a2 2 0 0 0 2 1.6h9.7a2 2 0 0 0 2-1.6L23 6H6"/>',
       "jam": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
       "uang": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.6"/><path d="M6 10v.01M18 14v.01"/>',
       "orang": '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
       "ukur": '<path d="M3 17L17 3l4 4L7 21z"/><path d="M7 13l2 2M10 10l2 2M13 7l2 2"/>',
       "kotak": '<path d="M21 8l-9-5-9 5v8l9 5 9-5V8z"/><path d="M3 8l9 5 9-5M12 13v8"/>',
       "file": '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6"/>'}
def ikon(n): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{ICO.get(n, ICO["file"])}</svg>'
PANAH = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M8 12h8M13 8l4 4-4 4"/></svg>'

def ang(n):
    n = int(n)
    return f'<style>@keyframes h{n}{{from{{--n:0}}to{{--n:{n}}}}}</style><span class="ang" style="--n:{n};animation-name:h{n}"></span>'

def M(label, v, w=MARUN, ik="file", sub=""):
    return dict(label=label, v=v, w=w, ik=ik, sub=sub)
def metrik(items):
    h = "".join(f'<div class="sc" style="--c:{i["w"]};animation-delay:{k * .08}s"><div class="top">{ikon(i["ik"])}<div class="r"><div class="n">{i["v"]}</div><div class="t">{i["label"]}</div></div></div>'
                f'<div class="bt"><span>{i["sub"] or "&nbsp;"}</span>{PANAH}</div></div>' for k, i in enumerate(items))
    st.markdown(f'<div class="mk-grid">{h}</div>', unsafe_allow_html=True)

def bar(label, persen, warna=MARUN):
    st.markdown(f'<small>{label} - <b>{int(persen)}%</b></small><div class="bar"><i style="--c:{warna};width:{min(max(persen, 0), 100)}%"></i></div>', unsafe_allow_html=True)
def stepper(status):
    i = STATUS.index(status)
    h = "".join(f'<div class="st {"done" if k < i else "now" if k == i else ""}"><span>{"✓" if k < i else k + 1}</span><small>{t}</small></div>' for k, t in enumerate(STATUS))
    st.markdown(f'<div class="stp">{h}</div>', unsafe_allow_html=True)
def wa(nomor, teks):
    n = nomor.strip().lstrip("0"); return f"https://wa.me/62{n}?text={quote(teks)}"
def judul(t, sub=""):
    sub = sub or FASE.get(t, "")
    st.markdown(f'<div class="pt">{t}' + (f'<small>{sub}</small>' if sub else "") + '</div>', unsafe_allow_html=True)
    if "user" in st.session_state: tampil_flash(); panel_notif()

def panel_notif():
    u = st.session_state.user
    rows = q("SELECT * FROM notif WHERE user_id=? ORDER BY id DESC LIMIT 8", (u["id"],))
    n = q("SELECT COUNT(*) n FROM notif WHERE user_id=? AND dibaca=0", (u["id"],))[0]["n"]
    with st.expander(f":material/notifications: Notifikasi" + (f" ({n} baru)" if n else ""), expanded=n > 0):
        if not rows: st.caption("Belum ada notifikasi.")
        for r in rows: st.markdown(f"{':red[●]' if not r['dibaca'] else ':gray[●]'} **{r['tgl']}** - {r['pesan']}")
        if n and st.button("Tandai semua dibaca", key="nt_baca"): run("UPDATE notif SET dibaca=1 WHERE user_id=?", (u["id"],)); st.rerun()

def ubah_status(o, s):
    """Ubah status dan simpan tanggal siap diambil tanpa menghapus riwayat."""
    if s == "Siap diambil":
        run("UPDATE pesanan SET status=?, selesai_real=?, tanggal_siap=? WHERE id=?",
            (s, o["selesai_real"] or str(date.today()), datetime.now().isoformat(timespec="minutes"), o["id"]))
    else:
        run("UPDATE pesanan SET status=?, selesai_real=? WHERE id=?",
            (s, (o["selesai_real"] or str(date.today())) if s in STATUS[4:] else None, o["id"]))
    catat(f"status pesanan {o['id']} -> {s}")
    if s == "Siap diambil":
        notif(o["pelanggan_id"], f"Pesanan {o['jenis']} Anda siap diambil." + (f" Sisa tagihan {rp(o['sisa'])}." if o["sisa"] > 0 else " Sudah lunas."))
    else: notif(o["pelanggan_id"], f"Status pesanan {o['jenis']} Anda sekarang: {s}.")
    flash(f"{o['pelanggan']} - {o['jenis']}: status sekarang {s}.")
    if s == "Diambil" and o["sisa"] > 0: flash(f"Masih ada sisa tagihan {rp(o['sisa'])} untuk pesanan ini.", "warning")

def teks_wa_siap(o):
    return f"Halo {o['pelanggan']}, pesanan {o['jenis']} Anda sudah siap diambil." + (f" Sisa pembayaran {rp(o['sisa'])}." if o["sisa"] > 0 else "") + " Terima kasih 🙏 - Jahitin ID"

def catat_bayar(p, j, t):
    """Catat pembayaran manual; pesanan baru masuk antrean setelah DP wajib terpenuhi."""
    run("INSERT INTO bayar(pesanan_id,jumlah,tipe,tgl) VALUES(?,?,?,?)",
        (p["id"], j, t, str(date.today())))
    total_dibayar = p["dibayar"] + j
    sisa = p["total"] - total_dibayar
    catat(f"bayar {t} {rp(j)} pesanan {p['id']}")
    st.session_state["_pilih_bayar"] = p["id"]

    if p["status"] == "Menunggu DP" and total_dibayar >= p["dp_wajib"]:
        run("UPDATE pesanan SET status='Diterima' WHERE id=?", (p["id"],))
        notif(p["pelanggan_id"],
              f"DP pesanan {p['jenis']} sudah dikonfirmasi. Pesanan masuk antrean pengerjaan.")
        flash(f"DP terpenuhi. Pesanan #{p['id']:04d} sekarang masuk antrean pengerjaan.")
    elif p["status"] == "Menunggu DP":
        kurang = max(p["dp_wajib"] - total_dibayar, 0)
        notif(p["pelanggan_id"],
              f"Pembayaran DP {rp(j)} sudah dicatat. Sisa DP yang perlu dipenuhi {rp(kurang)}.")
        flash(f"Pembayaran dicatat. Masih kurang {rp(kurang)} dari DP wajib.", "warning")
    elif sisa <= 0:
        pesan = f"Pesanan {p['jenis']} {p['pelanggan']} LUNAS."
        if p["status"] == "Siap diambil":
            pesan += " Pembayaran lunas. Penjahit tetap perlu mencatat metode penyerahan dan konfirmasi penerimaan pakaian."
        notif(p["pelanggan_id"],
              f"Pembayaran {rp(j)} tercatat. Pesanan {p['jenis']} Anda lunas, terima kasih! Nota akhir ada di menu Pesanan & Nota.")
        flash(pesan)
        st.session_state["_balon"] = True
    else:
        notif(p["pelanggan_id"],
              f"Pembayaran {t} {rp(j)} tercatat untuk {p['jenis']}. Sisa tagihan {rp(sisa)}.")
        flash(f"{t} {rp(j)} tercatat. Sisa tagihan {rp(sisa)}.")

def halaman_akun():
    u = st.session_state.user
    st.markdown(f"**{u['nama']}** · {u['role']} · username `{u['username']}`")
    with st.form("gp", clear_on_submit=True):
        lama = st.text_input("Password lama", type="password"); baru = st.text_input("Password baru (min. 6 karakter)", type="password"); ulang = st.text_input("Ulangi password baru", type="password")
        if st.form_submit_button("Ganti password", type="primary"):
            if not q("SELECT 1 FROM users WHERE id=? AND pw=?", (u["id"], hp(lama))): st.error("Password lama salah.")
            elif len(baru) < 6 or baru != ulang: st.error("Password baru minimal 6 karakter dan harus sama dengan pengulangannya.")
            else: run("UPDATE users SET pw=? WHERE id=?", (hp(baru), u["id"])); catat("ganti password"); flash("Password berhasil diganti."); st.rerun()

def balas_laporan(l, txt):
    """Langkah 39-44: Admin menjalankan aksi akun (jika ada), mencatat log, lalu membalas penjahit."""
    jn = l["jenis"] or "Umum"; hasil = txt.strip()
    if l["target"] and jn == "Reset password pelanggan":
        pw = "".join(secrets.choice(string.ascii_lowercase + string.digits) for _ in range(8))
        run("UPDATE users SET pw=? WHERE id=?", (hp(pw), l["target"])); catat(f"reset password {l['t_hp']}")
        hasil = f"Password baru untuk {l['t_nama']}: {pw} (minta pelanggan menggantinya di menu Akun Saya). " + hasil
    elif l["target"] and jn in JENIS_AKUN[1:]:
        on = int(jn.startswith("Aktifkan")); run("UPDATE users SET aktif=? WHERE id=?", (on, l["target"])); catat(f"{'aktifkan' if on else 'nonaktifkan'} akun {l['t_hp']}")
        hasil = f"Akun {l['t_nama']} sudah {'diaktifkan kembali' if on else 'dinonaktifkan'}. " + hasil
    hasil = hasil.strip()
    if not hasil: return False
    run("UPDATE laporan SET balasan=?, tgl_balas=?, status='Selesai' WHERE id=?", (hasil, datetime.now().strftime("%Y-%m-%d %H:%M"), l["id"]))
    for x in q("SELECT id FROM users WHERE username=?", (l["dari"],)): notif(x["id"], f"Admin membalas laporan #{l['id']} ({jn}): {hasil}")
    return True
def menu(opsi, ik):
    st.sidebar.markdown('<div class="nv">NAVIGASI</div>', unsafe_allow_html=True)
    role = st.session_state.get("user", {}).get("role", "user")
    key = f"_nav_{role}"
    halaman_url = _qp_get("page")
    if halaman_url in opsi and st.session_state.get(key) not in opsi:
        st.session_state[key] = halaman_url
    if st.session_state.get(key) not in opsi:
        st.session_state[key] = opsi[0]
    pilihan = st.sidebar.radio("Menu", opsi, index=opsi.index(st.session_state[key]),
        format_func=lambda o: f":material/{ik[o]}: {o}", label_visibility="collapsed", key=key)
    if _qp_get("page") != pilihan:
        _qp_set(page=pilihan)
    return pilihan
def grafik_pemasukan():
    d = {r["t"]: r["n"] for r in q("SELECT tgl t, SUM(jumlah) n FROM bayar GROUP BY tgl")}
    data = {str(date.today() - timedelta(days=29 - k)): d.get(str(date.today() - timedelta(days=29 - k)), 0) for k in range(30)}
    with st.container(border=True):
        st.markdown('<div class="ctitle">Pemasukan (pembayaran diterima) 30 hari terakhir</div>', unsafe_allow_html=True)
        st.bar_chart(data, color=MARUN, height=240)

def pesanan_lengkap(where="1=1", a=()):
    rows = q(f"""SELECT p.*, u.nama pelanggan, u.hp pelanggan_hp,
                 pj.nama AS penjahit_nama,
                 COALESCE((SELECT SUM(jumlah) FROM bayar WHERE pesanan_id=p.id),0) dibayar
                 FROM pesanan p
                 JOIN users u ON u.id=p.pelanggan_id
                 LEFT JOIN users pj ON pj.id=p.penjahit_id
                 WHERE {where} ORDER BY tgl_selesai, p.id""", a)
    for r in rows:
        r["total"] = int(r["total"] or 0)
        r["dp_wajib"] = int(r.get("dp_wajib") or 0)
        r["sisa"] = r["total"] - r["dibayar"]
        r["hari"] = (date.fromisoformat(r["tgl_selesai"]) - date.today()).days
        r["aktif"] = r["status"] in STATUS[:5]            # belum diambil & tidak batal
        r["proses"] = r["status"] in STATUS[:4]           # belum siap diambil
        r["mendesak"] = r["hari"] <= 3 and r["proses"]
        r["telat"] = (r["status"] in STATUS) and ((r["selesai_real"] or str(date.today())) > r["tgl_selesai"])
        r["dp_kecil"] = 0 < r["dibayar"] < r["total"] * 0.5 and r["total"] > 0
        r["bahan_siap"] = 1 if r["bahan_siap"] is None else r["bahan_siap"]
    return rows

def umur_ukuran(tgl):
    h = (date.today() - date.fromisoformat(tgl)).days
    return (":green[●] Pakai ulang", h) if h <= 90 else (":orange[●] Cek ulang", h) if h <= 365 else (":red[●] Ukur ulang", h)

def terakhir(pid):
    d = {}
    for u in q("SELECT * FROM ukuran WHERE pelanggan_id=? AND diperiksa IN (0,1) ORDER BY id", (pid,)): d[u["jenis"]] = json.loads(u["data"])
    return d

def daftar_ukuran_pakaian(jenis, bagian_seragam=None, bawahan_seragam=None):
    """Mengembalikan label versi dan daftar ukuran yang sesuai pilihan aktif."""
    if jenis != "Seragam":
        return jenis, list(PEMETAAN_UKURAN.get(jenis, []))

    bagian = bagian_seragam or "Atasan"
    if bagian == "Atasan":
        return "Seragam - Atasan", list(UKURAN_ATAS)

    jenis_bawah = bawahan_seragam or "Celana panjang"
    ukuran_bawah = list(PEMETAAN_UKURAN.get(jenis_bawah, UKURAN_CELANA))
    if bagian == "Bawahan":
        return f"Seragam - Bawahan ({jenis_bawah})", ukuran_bawah

    # dict.fromkeys menjaga urutan sekaligus menghilangkan ukuran duplikat.
    gabungan = list(dict.fromkeys(UKURAN_ATAS + ukuran_bawah))
    return f"Seragam - Keduanya ({jenis_bawah})", gabungan


def _ukuran_widget_key(prefix, jenis_versi, nama_ukuran):
    """Key stabil dan unik per halaman, jenis pakaian, bagian, dan ukuran."""
    identitas = f"{prefix}|{jenis_versi}|{nama_ukuran}"
    return f"ukur_{hashlib.md5(identitas.encode('utf-8')).hexdigest()}"


def form_ukuran(key, lama=None):
    """Form ukuran dinamis; selector berada di luar form agar rerun langsung."""
    jenis = st.selectbox(
        "Jenis pakaian", PAKAIAN,
        key=f"{key}_jenis_pakaian"
    )

    bagian_seragam = None
    bawahan_seragam = None
    if jenis == "Seragam":
        bagian_seragam = st.selectbox(
            "Bagian seragam", ["Atasan", "Bawahan", "Keduanya"],
            key=f"{key}_bagian_seragam"
        )
        if bagian_seragam in ("Bawahan", "Keduanya"):
            bawahan_seragam = st.selectbox(
                "Jenis bawahan seragam", JENIS_BAWAHAN_SERAGAM,
                key=f"{key}_jenis_bawahan"
            )

    jenis_versi, daftar = daftar_ukuran_pakaian(
        jenis, bagian_seragam, bawahan_seragam
    )
    st.caption("Masukkan ukuran sesuai bagian pakaian yang dipilih (cm).")

    data = {}
    token_form = hashlib.md5(jenis_versi.encode("utf-8")).hexdigest()[:10]
    with st.form(f"{key}_form_{token_form}"):
        cols = st.columns(2)
        for i, nama in enumerate(daftar):
            data[nama] = cols[i % 2].number_input(
                f"{nama} (cm)", min_value=0.0, max_value=300.0,
                value=0.0, step=0.5,
                key=_ukuran_widget_key(key, jenis_versi, nama)
            )

        yakin = st.checkbox(
            "Saya sudah cek ulang angka di atas (khusus jika berbeda jauh dari ukuran lama)",
            key=f"{key}_konfirmasi_{token_form}"
        )
        kirim = st.form_submit_button("Simpan ukuran", type="primary")

    if kirim:
        salah = [k for k, v in data.items() if v and not 5 <= v <= 250]
        ukuran_lama = (lama or {}).get(jenis_versi, {})
        selisih = [
            f"{k}: {data[k]:g} vs lama {v:g}"
            for k, v in ukuran_lama.items()
            if k in data and data[k] and abs(data[k] - v) > LONJAKAN
        ]
        if not any(data.values()):
            st.error("Isi minimal satu ukuran (cm).")
        elif salah:
            st.error("Ukuran tidak masuk akal (5-250 cm): " + ", ".join(salah))
        elif selisih and not yakin:
            st.warning(
                f"Selisih lebih dari {LONJAKAN} cm dari ukuran lama "
                f"({'; '.join(selisih)}). Cek ulang lalu centang konfirmasi."
            )
        else:
            return jenis_versi, {k: v for k, v in data.items() if v}
    return None

def nota(p, kunci=""):
    byr = q("SELECT * FROM bayar WHERE pesanan_id=? ORDER BY tgl", (p["id"],))
    baris = "".join(f"<tr><td>{b['tgl']}</td><td>{b['tipe']}</td><td align=right>{rp(b['jumlah'])}</td></tr>" for b in byr)
    lunas = "<b>LUNAS</b> - nota akhir, terima kasih" if p["sisa"] <= 0 else f"Sisa tagihan: <b>{rp(p['sisa'])}</b>"
    st.markdown(f"""<div class="nota"><div class="kop"><i class="lgi"></i><div><b>Jahitin ID</b><br><small>Custom made for you</small></div></div><h4>Nota #{p['id']:04d}</h4>Pelanggan: <b>{p['pelanggan']}</b><br>
    {p['jenis']} - selesai {p['tgl_selesai']} ({p['status']})<br>Total: <b>{rp(p['total'])}</b><table width=100%>{baris}</table>{lunas}</div>""", unsafe_allow_html=True)
    teks = f"JAHITIN ID - Custom made for you\nNOTA #{p['id']:04d}\n{p['pelanggan']} - {p['jenis']}\nSelesai: {p['tgl_selesai']}\nTotal: {rp(p['total'])}\n" + \
           "".join(f"{b['tgl']} {b['tipe']}: {rp(b['jumlah'])}\n" for b in byr) + f"Sisa: {rp(max(p['sisa'], 0))}"
    st.download_button("Unduh nota", teks, f"nota_{p['id']:04d}.txt", key=f"dl{kunci}{p['id']}")


# ---------- Login / Daftar ----------
def halaman_login():
    """Autentikasi terpisah berdasarkan aktor yang dipilih dari halaman awal."""
    role_label = {"pelanggan": "Pelanggan", "penjahit": "Penjahit", "admin": "Admin"}
    role_icon = {"pelanggan": "", "penjahit": "", "admin": ""}
    role = st.session_state.get("_auth_role")

    st.markdown("""<style>
    .auth-head{background:linear-gradient(135deg,#49352B,#795C4B);padding:28px;border-radius:16px;text-align:center;color:#fff;margin-bottom:20px}
    .auth-head h1{color:#fff;margin:0;font-family:Georgia,serif;letter-spacing:2px}
    .auth-sub{color:#f3e8df;font-size:13px;margin-top:6px}
    </style>""", unsafe_allow_html=True)
    st.markdown('<div class="auth-head"><h1>JAHITIN ID</h1><div class="auth-sub">CUSTOM MADE FOR YOU</div></div>', unsafe_allow_html=True)
    tampil_flash()

    with st.expander("Akun uji otomatis Jahitin ID"):
        st.caption("Akun demonstrasi dibuat otomatis saat aplikasi dijalankan. Pilih peran, lalu gunakan tombol Masuk Otomatis.")
        st.table([
            {"Peran": "Admin", "Nama": "Admin Jahitin ID", "Username": "admin", "Password": "AdminJahit26!"},
            {"Peran": "Penjahit", "Nama": "Naura Khayla", "Username": "naura", "Password": "NauraJahit26!"},
            {"Peran": "Pelanggan", "Nama": "Anya Clarisse", "Username": "anya", "Password": "AnyaJahit26!"},
        ])
        st.caption("Nomor HP disimpan dalam format 62 tanpa tanda +. Nomor yang sama boleh digunakan oleh akun dengan role berbeda; pilih role yang sesuai saat login. Data pesanan uji Anya–Naura dibuat satu kali agar komunikasi dapat langsung dites.")

    if not role:
        st.markdown("## Mau masuk atau daftar sebagai apa?")
        st.caption("Pilih jenis akun terlebih dahulu. Setiap aktor memiliki halaman masuk dan pendaftaran masing-masing.")
        c1,c2,c3=st.columns(3)
        for col, r, desc in [
            (c1,"pelanggan","Pesan layanan jahit dan pantau pesanan"),
            (c2,"penjahit","Kelola pesanan dan progres jahitan"),
            (c3,"admin","Kelola akun dan operasional sistem")]:
            with col:
                st.markdown(f"### {role_icon[r]} {role_label[r]}")
                st.caption(desc)
                if st.button(f"Pilih {role_label[r]}", key=f"pilih_{r}", use_container_width=True, type="primary"):
                    st.session_state["_auth_role"] = r
                    st.rerun()
        if st.button("← Kembali ke Beranda", key="auth_back_roles"):
            st.session_state["_halaman_awal"]="beranda"; st.rerun()
        return

    st.markdown(f"## {role_icon[role]} Masuk sebagai {role_label[role]}")
    if st.button("← Ganti jenis akun", key="ganti_role"):
        st.session_state.pop("_auth_role",None); st.rerun()

    tab_names = ["Masuk"] if role == "admin" else ["Masuk", "Daftar"]
    tabs=st.tabs(tab_names)
    with tabs[0]:
        # Form tetap terisi otomatis, dan tersedia tombol sekali klik untuk akun uji.
        akun_default = {
            "admin": ("admin", "AdminJahit26!"),
            "penjahit": ("naura", "NauraJahit26!"),
            "pelanggan": ("anya", "AnyaJahit26!"),
        }
        default_username, default_password = akun_default[role]
        if DEMO_LOGIN and st.button(f"⚡ Masuk Otomatis sebagai {role_label[role]}",
                                    key=f"login_otomatis_{role}", type="primary", use_container_width=True):
            akun_cepat = q(
                "SELECT * FROM users WHERE LOWER(TRIM(username))=LOWER(?) AND pw=? AND LOWER(TRIM(role))=? AND aktif=1 LIMIT 1",
                (default_username, hp(default_password), role)
            )
            if akun_cepat:
                st.session_state.user = dict(akun_cepat[0])
                buat_sesi(akun_cepat[0]["id"])
                st.session_state.pop("_auth_role", None)
                catat("login otomatis akun demonstrasi")
                flash(f"Selamat datang, {akun_cepat[0]['nama']}!")
                st.rerun()
            else:
                st.error("Akun uji belum tersedia. Muat ulang aplikasi atau periksa database.")
        with st.form(f"login_{role}"):
            ident=st.text_input(
                "Username / Nomor HP",
                value=default_username if role != "pelanggan" else "",
                placeholder="Masukkan username atau nomor HP yang terdaftar pada role ini"
            )
            password=st.text_input(
                "Password", type="password", value=default_password if role != "pelanggan" else "",
                placeholder="Masukkan password yang dibuat saat daftar"
            )
            submit=st.form_submit_button(f"Masuk sebagai {role_label[role]}",type="primary", use_container_width=True)
        if submit:
            ident=ident.strip()
            # Ambil akun sesuai peran terlebih dahulu, lalu cocokkan username/nomor HP
            # secara toleran terhadap format 08..., 628..., +62..., spasi, dan tanda hubung.
            kandidat_akun = q(
                "SELECT * FROM users WHERE LOWER(TRIM(role))=? ORDER BY id DESC",
                (role,)
            )
            ident_lower = ident.casefold()
            ident_hp = normalisasi_hp_login(ident)
            akun = []
            password_hash = hp(password)
            for kandidat in kandidat_akun:
                username_kandidat = str(kandidat.get("username") or "").strip()
                hp_kandidat = str(kandidat.get("hp") or "").strip()
                cocok_identitas = (
                    username_kandidat.casefold() == ident_lower
                    or (ident_hp and normalisasi_hp_login(hp_kandidat) == ident_hp)
                    or (ident_hp and normalisasi_hp_login(username_kandidat) == ident_hp)
                    or (ident_hp and q(
                        "SELECT 1 FROM auth_phone_aliases WHERE user_id=? AND phone=? LIMIT 1",
                        (kandidat["id"], ident_hp)
                    ))
                )
                if not cocok_identitas:
                    continue
                password_tersimpan = str(kandidat.get("pw") or "")
                if password_tersimpan == password_hash:
                    akun = [kandidat]
                    break
                # Kompatibilitas untuk akun lama yang tersimpan sebagai teks biasa:
                # setelah login berhasil, langsung migrasikan ke hash aplikasi.
                if password_tersimpan == password:
                    run("UPDATE users SET pw=? WHERE id=?", (password_hash, kandidat["id"]))
                    kandidat["pw"] = password_hash
                    akun = [kandidat]
                    break
            if not akun:
                st.error(f"Akun {role_label[role].lower()} tidak ditemukan atau password salah. Periksa jenis akun, nomor HP, dan password.")
            elif not akun[0].get("aktif",1):
                st.error("Akun penjahit masih menunggu aktivasi Admin. Silakan tunggu hingga akun diaktifkan.")
            else:
                st.session_state.user=dict(akun[0]); st.session_state.user["role"]=role
                buat_sesi(akun[0]["id"])
                st.session_state.pop("_auth_role",None)
                catat("login")
                flash(f"Selamat datang, {akun[0]['nama']}!")
                st.rerun()

    if role != "admin":
        with tabs[1]:
            if role == "pelanggan":
                st.caption("Buat akun pelanggan untuk memesan layanan Jahitin ID.")
                with st.form("daftar_pelanggan_baru",clear_on_submit=True):
                    nama=st.text_input("Nama lengkap")
                    hp_user=st.text_input("Nomor HP",placeholder="Contoh: 081234567890")
                    pw=st.text_input("Password",type="password",help="Minimal 6 karakter")
                    pw2=st.text_input("Ulangi password",type="password")
                    daftar=st.form_submit_button("Daftar sebagai Pelanggan",type="primary",use_container_width=True)
                if daftar:
                    hp_normal = normalisasi_hp_login(hp_user)
                    if not nama.strip() or not hp_normal or len(hp_normal) < 10 or len(pw)<6:
                        st.error("Lengkapi nama, nomor HP Indonesia yang valid, dan password minimal 6 karakter.")
                    elif pw != pw2:
                        st.error("Konfirmasi password belum sama.")
                    elif q("SELECT 1 FROM users WHERE LOWER(TRIM(role))='pelanggan' AND (hp=? OR LOWER(username)=LOWER(?))",
                           (hp_normal,hp_normal)):
                        st.error("Nomor HP tersebut sudah terdaftar sebagai akun pelanggan.")
                    else:
                        uid=run("INSERT INTO users(username,nama,hp,pw,role,aktif) VALUES(?,?,?,?, 'pelanggan',1)",
                                (hp_normal,nama.strip(),hp_normal,hp(pw)))

                        # Setelah pelanggan berhasil mendaftar, langsung buat sesi login.
                        # Tidak perlu kembali ke tab Masuk atau mengetik password lagi.
                        akun_baru = q("SELECT * FROM users WHERE id=? AND role='pelanggan' LIMIT 1", (uid,))
                        if akun_baru:
                            st.session_state.user = dict(akun_baru[0])
                            buat_sesi(uid)
                            st.session_state.pop("_auth_role", None)
                            st.session_state["_halaman_awal"] = "auth"
                            catat(f"registrasi dan login otomatis pelanggan {hp_user.strip()}", hp_user.strip())
                            flash(f"Selamat datang di Jahitin ID, {nama.strip()}! Pendaftaran berhasil dan Anda sudah masuk.")
                            st.rerun()
                        else:
                            st.error("Pendaftaran tersimpan, tetapi sesi login belum dapat dibuat. Silakan masuk menggunakan nomor HP dan password.")
            else:
                st.caption("Penjahit dapat mendaftar sendiri. Akun akan aktif setelah disetujui Admin.")
                with st.form("daftar_penjahit_multi",clear_on_submit=True):
                    nama=st.text_input("Nama lengkap penjahit")
                    username=st.text_input("Username penjahit")
                    hp_user=st.text_input("Nomor HP")
                    pw=st.text_input("Password",type="password",help="Minimal 6 karakter")
                    pw2=st.text_input("Ulangi password",type="password")
                    daftar=st.form_submit_button("Daftar sebagai Penjahit",type="primary",use_container_width=True)
                if daftar:
                    hp_normal = normalisasi_hp_login(hp_user)
                    if not nama.strip() or not username.strip() or not hp_normal or len(hp_normal) < 10 or len(pw)<6:
                        st.error("Lengkapi semua data. Masukkan nomor HP Indonesia yang valid dan password minimal 6 karakter.")
                    elif pw != pw2:
                        st.error("Konfirmasi password belum sama.")
                    elif q("SELECT 1 FROM users WHERE LOWER(TRIM(username))=LOWER(?)",(username.strip(),)):
                        st.error("Username sudah digunakan. Nomor HP boleh sama dengan akun role lain.")
                    else:
                        run("INSERT INTO users(username,nama,hp,pw,role,aktif) VALUES(?,?,?,?, 'penjahit',0)",
                            (username.strip(),nama.strip(),hp_normal,hp(pw)))
                        notif_role("admin",f"Pendaftaran penjahit baru: {nama.strip()} (username {username.strip()}). Tinjau dan aktifkan melalui menu Akun.")
                        catat(f"registrasi penjahit {username.strip()}",username.strip())
                        st.success("Pendaftaran berhasil dikirim. Akun penjahit tetap menunggu persetujuan Admin. Setelah disetujui dan diaktifkan, penjahit dapat login menggunakan akunnya sendiri.")

    if role == "pelanggan":
        with st.expander("Lupa password pelanggan"):
            with st.form("reset_pw_pelanggan"):
                hp_reset=st.text_input("Nomor HP terdaftar")
                nama_reset=st.text_input("Nama lengkap")
                pw_baru=st.text_input("Password baru",type="password")
                reset=st.form_submit_button("Atur ulang password")
            if reset:
                akun=q("SELECT * FROM users WHERE hp=? AND LOWER(TRIM(role))='pelanggan'",
                       (normalisasi_hp_login(hp_reset),))
                if akun and akun[0]["nama"].lower()==nama_reset.strip().lower() and len(pw_baru)>=6:
                    run("UPDATE users SET pw=? WHERE id=?",(hp(pw_baru),akun[0]["id"]))
                    st.success("Password berhasil diubah. Silakan login kembali.")
                else: st.error("Data tidak cocok atau password minimal 6 karakter belum terpenuhi.")


# ========================================================
# LANDING PAGE JAHITIN ID
# ========================================================
def halaman_depan():

    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;600;700&family=DM+Sans:wght@400;500;600;700&display=swap');

    .stApp {
        background: #F7F8F3;
        font-family: 'DM Sans', sans-serif;
    }

    .block-container {
        padding-top: 1.5rem;
        max-width: 1250px;
    }

    .landing-nav {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 12px 0 22px;
        border-bottom: 1px solid #DDE5DC;
        margin-bottom: 35px;
    }

    .landing-brand {
        color: #064E3B;
        font-family: 'Playfair Display', serif;
        font-size: 27px;
        font-weight: 700;
        letter-spacing: 1px;
    }

    .landing-brand small {
        display: block;
        font-family: 'DM Sans', sans-serif;
        font-size: 9px;
        letter-spacing: 4px;
        color: #B18B45;
        font-weight: 600;
    }

    .landing-tag {
        color: #B18B45;
        font-size: 10px;
        letter-spacing: 3px;
        font-weight: 700;
        margin-bottom: 15px;
    }

    .landing-title {
        color: #064E3B;
        font-family: 'Playfair Display', serif;
        font-size: clamp(38px, 5vw, 65px);
        line-height: 1.12;
        font-weight: 600;
        margin: 0 0 20px;
    }

    .landing-title span {
        color: #B18B45;
        font-style: italic;
    }

    .landing-desc {
        color: #68766D;
        font-size: 14px;
        line-height: 1.9;
        max-width: 480px;
        margin-bottom: 25px;
    }

    .landing-hero-image {
        width: 100%;
        height: 440px;
        object-fit: cover;
        border-radius: 4px;
        box-shadow: 12px 12px 0 #D8C69F;
    }

    .landing-section {
        text-align: center;
        margin-top: 90px;
        margin-bottom: 30px;
    }

    .landing-section small {
        color: #B18B45;
        letter-spacing: 4px;
        font-size: 10px;
        font-weight: 700;
    }

    .landing-section h2 {
        color: #064E3B;
        font-family: 'Playfair Display', serif;
        font-size: 37px;
        margin: 8px 0;
    }

    .landing-section p {
        color: #718078;
        font-size: 13px;
    }

    .landing-feature {
        background: #FFFFFF;
        padding: 25px 20px;
        min-height: 175px;
        border: 1px solid #E3E8E0;
        border-top: 3px solid #B18B45;
        border-radius: 5px;
    }

    .landing-feature h4 {
        color: #064E3B;
        font-family: 'Playfair Display', serif;
        font-size: 19px;
        margin: 0 0 12px;
    }

    .landing-feature p {
        color: #718078;
        font-size: 12px;
        line-height: 1.8;
    }

    .landing-collection {
        background: #FFFFFF;
        border: 1px solid #E5E8E1;
        padding-bottom: 15px;
        text-align: center;
    }

    .landing-collection img {
        width: 100%;
        height: 260px;
        object-fit: cover;
    }

    .landing-collection h4 {
        color: #064E3B;
        font-family: 'Playfair Display', serif;
        font-size: 20px;
        margin: 15px 0 5px;
    }

    .landing-collection p {
        color: #718078;
        font-size: 11px;
    }

    .landing-about {
        background: #064E3B;
        padding: 45px 35px;
        text-align: center;
        margin-top: 85px;
        border-bottom: 4px solid #C5A45D;
    }

    .landing-about h2 {
        color: #FFFFFF;
        font-family: 'Playfair Display', serif;
        font-size: 34px;
    }

    .landing-about p {
        color: #D6E5DC;
        font-size: 13px;
        line-height: 1.9;
        max-width: 720px;
        margin: auto;
    }

    .landing-footer {
        text-align: center;
        padding: 25px 10px;
        color: #718078;
        font-size: 11px;
        border-top: 1px solid #DDE5DC;
        margin-top: 45px;
    }

    div.stButton > button {
        border-radius: 3px;
        font-family: 'DM Sans', sans-serif;
        font-weight: 700;
        letter-spacing: 1px;
        min-height: 45px;
    }

    div.stButton > button[kind="primary"] {
        background: #064E3B;
        border: 1px solid #064E3B;
        color: white;
    }

    div.stButton > button[kind="secondary"] {
        color: #064E3B;
        border: 1px solid #B18B45;
        background: transparent;
    }
    </style>
    """, unsafe_allow_html=True)

    # NAVBAR
    st.markdown("""
    <div class="landing-nav">
        <div class="landing-brand">
            JAHITIN ID
            <small>CUSTOM MADE FOR YOU</small>
        </div>
        <div style="color:#064E3B;font-size:11px;letter-spacing:2px;">
            PERSONAL TAILORING MANAGEMENT
        </div>
    </div>
    """, unsafe_allow_html=True)


    # HERO
    col_left, col_right = st.columns(
        [1.2, 1],
        gap="large",
        vertical_alignment="center"
    )

    with col_left:
        st.markdown("""
        <div>
            <div class="landing-tag">THE ART OF PERSONAL TAILORING</div>
            <h1 class="landing-title">
                Every Stitch<br>
                Tells Your <span>Story.</span>
            </h1>
            <p class="landing-desc">
                Wujudkan busana yang mencerminkan karakter dan gaya
                personalmu. Jahitin ID membantu mengelola proses
                jahit dengan lebih praktis, teratur, dan profesional.
            </p>
        </div>
        """, unsafe_allow_html=True)

        tombol1, tombol2 = st.columns(2)

        with tombol1:
            if st.button(
                "MASUK",
                type="primary",
                width="stretch",
                key="landing_masuk"
            ):
                st.session_state["_halaman_awal"] = "auth"
                st.session_state.pop("_auth_role", None)
                st.rerun()

        with tombol2:
            if st.button(
                "DAFTAR",
                type="secondary",
                width="stretch",
                key="landing_daftar"
            ):
                st.session_state["_halaman_awal"] = "auth"
                st.session_state.pop("_auth_role", None)
                st.rerun()

    with col_right:
        # Baca GIF dari folder yang sama dengan file Python.
        # Tag HTML digunakan agar animasi GIF tetap bergerak.
        nama_gif = "Jahitin ID Tailoring Services Animation (0.75x).gif"
        lokasi_gif = os.path.join(os.path.dirname(os.path.abspath(__file__)), nama_gif)

        if os.path.isfile(lokasi_gif):
            with open(lokasi_gif, "rb") as file_gif:
                gif_base64 = base64.b64encode(file_gif.read()).decode("utf-8")

            html_gif = (
                '<div style="width:100%;display:flex;align-items:center;justify-content:center;">'
                f'<img src="data:image/gif;base64,{gif_base64}" '
                'alt="Animasi layanan jahit dan permak Jahitin ID" '
                'style="width:100%;max-width:620px;height:auto;display:block;border-radius:18px;">'
                '</div>'
            )
            st.markdown(html_gif, unsafe_allow_html=True)
        else:
            st.warning(
                f"File GIF belum ditemukan: {nama_gif}. "
                "Letakkan file GIF di folder yang sama dengan file Python aplikasi."
            )

    # KEUNGGULAN
    st.markdown("""
    <div class="landing-section">
        <small>WHY JAHITIN ID</small>
        <h2>Everything in One Place</h2>
        <p>Pengelolaan usaha jahit yang lebih mudah dan terorganisir.</p>
    </div>
    """, unsafe_allow_html=True)

    fitur = st.columns(4)

    daftar_fitur = [
        ("01", "Data Pelanggan", "Simpan informasi pelanggan dan ukuran dalam satu sistem."),
        ("02", "Kelola Pesanan", "Pantau setiap pesanan dan progres pengerjaan jahitan."),
        ("03", "Pembayaran", "Catat transaksi dan pantau tagihan pelanggan."),
        ("04", "Laporan Usaha", "Lihat ringkasan aktivitas dan perkembangan usaha.")
    ]

    for kolom, (nomor, nama, deskripsi) in zip(fitur, daftar_fitur):
        with kolom:
            st.markdown(f"""
            <div class="landing-feature">
                <div style="color:#B18B45;font-family:'Playfair Display';
                            font-size:25px;font-weight:700;">{nomor}</div>
                <h4>{nama}</h4>
                <p>{deskripsi}</p>
            </div>
            """, unsafe_allow_html=True)

    
    # KATALOG
    st.markdown("""
    <style>
    .katalog-card {
        width: 100%;
        height: 320px;
        overflow: hidden;
        border-radius: 14px;
        background: #F2F0E8;
    }

    .katalog-card img {
        width: 100%;
        height: 320px;
        object-fit: cover;
        display: block;
    }

    .landing-collection {
        padding: 12px 4px 18px 4px;
    }

    .landing-collection h4 {
        color: #064E3B;
        margin-bottom: 5px;
    }

    .landing-collection p {
        color: #777;
        font-size: 13px;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="landing-section">
        <small>OUR COLLECTION</small>
        <h2>Koleksi Jahitan</h2>
        <p>Inspirasi busana untuk berbagai kebutuhan dan momen spesial.</p>
    </div>
    """, unsafe_allow_html=True)

    katalog = [
        (
            "Kebaya",
            "Elegan untuk momen istimewa.",
            "https://images.booqablecdn.com/uploads/4694379199ed425fafdccb4f3a546f67/photo/photo/50a05621-0f40-4760-bacd-45301b3be1af/Bludru_Hijau_Pradevina1.jpeg"
        ),
        (
            "Dress",
            "Tampilan anggun dan modern.",
            "https://images.booqablecdn.com/uploads/4694379199ed425fafdccb4f3a546f67/photo/photo/748e6b9d-040b-4a42-b11c-769df1dae318/Hijau_Judis2.jpeg"
        ),
        (
            "Setelan Formal",
            "Rapi untuk setiap kesempatan.",
            "https://cdn.idntimes.com/content-images/post/20240507/dewandra-1715075840016-e875fc1c1091a7453f6ce348ac0967f8.jpeg"
        )
    ]

    kolom_katalog = st.columns(3, gap="medium")

    for kolom, (nama, deskripsi, gambar) in zip(kolom_katalog, katalog):
        with kolom:
            st.markdown(
                f"""
                <div class="katalog-card">
                    <img src="{gambar}" alt="{nama}">
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown(f"""
            <div class="landing-collection">
                <h4>{nama}</h4>
                <p>{deskripsi}</p>
            </div>
            """, unsafe_allow_html=True)

    # ABOUT

    # FOOTER
    st.markdown("""
    <div class="landing-footer">
        <b style="color:#064E3B;letter-spacing:2px;">JAHITIN ID</b><br>
        CUSTOM MADE FOR YOU<br><br>
        © 2026 Jahitin ID. All Rights Reserved.
    </div>
    """, unsafe_allow_html=True)


# ---------- Penjahit ----------
# ---------- Panduan Pengguna per peran ----------
PANDUAN = {
    "penjahit": {
        "intro": "Panduan ini untuk **Penjahit**: mengelola pesanan, tahap pengerjaan, pembayaran, dan nota pelanggan.",
        "alur": ["Pelanggan mengirim permintaan melalui menu **Buat Pesanan**.",
                 "Periksa permintaan dan detailnya di **Pesanan Masuk**.",
                 "Tentukan total harga dan DP wajib, lalu kirim tagihan ke pelanggan.",
                 "Setelah uang DP diterima, catat di **Pembayaran & Nota**. Pesanan otomatis masuk antrean.",
                 "Pindahkan tahap pengerjaan di **Papan Kerja** dan catat pelunasan."],
        "bagian": [
            ("Ringkasan", "home", """
Halaman pertama setelah masuk.
- **Pesanan aktif**: jumlah pesanan berjalan dibanding kapasitas maksimal (12 pesanan).
- **Ukuran masuk**: ukuran dari pelanggan yang belum Anda periksa.
- **Sisa tagihan**: total pembayaran yang belum diterima.
- **Mendesak (<=3 hari)**: pesanan yang harus segera dikerjakan.
- Di bawahnya ada bar kapasitas, grafik pemasukan 30 hari, pengingat, dan antrian pengerjaan (urut tanggal janji terdekat)."""),
            ("Papan Kerja", "view_kanban", """
Untuk memindahkan tahap pengerjaan. Ada lima kolom: **Diterima, Dipotong, Dijahit, Finishing, Siap diambil**.
1. Cari pesanan pada kolom tahapnya.
2. Klik tombol pada pesanan untuk memindahkannya ke tahap berikutnya.
3. Pelanggan otomatis mendapat notifikasi setiap tahap berpindah.
4. Saat **Siap diambil**, klik tombol WhatsApp untuk menghubungi pelanggan.

Status otomatis menjadi **Diambil** setelah pelunasan dicatat di Pembayaran & Nota."""),
            ("Dashboard", "dashboard", """
Ringkasan perkembangan usaha: total pesanan, persentase terlambat, piutang, rata-rata durasi pengerjaan, pesanan terlambat, pelanggan yang perlu ukur ulang (lebih dari 1 tahun), serta grafik pesanan per bulan dan pemasukan 30 hari."""),
            ("Pelanggan & Ukuran", "group", """
1. Pilih pelanggan di bagian atas (format: nama dan nomor HP).
2. Lihat total pesanan, sisa tagihan, riwayat pesanan, dan riwayat ukuran.
3. Untuk mencatat ukuran baru: pilih **Jenis pakaian**, isi ukuran dalam **cm**, lalu simpan.
4. Setiap perubahan tersimpan sebagai versi baru bertanggal.

Tips: ukur memakai pita ukur, pakaian tipis, dan jangan terlalu ditarik. Jika angka berbeda jauh dari ukuran lama, cek ulang sebelum menyimpan."""),
            ("Pesanan Masuk", "inbox", """
Untuk memeriksa permintaan dari pelanggan.
1. Buka detail permintaan dan periksa jenis layanan, ukuran, catatan, serta foto referensi.
2. Tentukan total harga dan nominal DP wajib.
3. Klik **Kirim tagihan dan DP**. Pelanggan akan mendapat notifikasi.
4. Setelah DP diterima secara tunai atau transfer, buka **Pembayaran & Nota** dan catat DP.
5. Pesanan otomatis berubah menjadi **Diterima** setelah jumlah DP yang tercatat memenuhi DP wajib."""),

            ("Pesanan", "shopping_cart", """
Untuk mencatat pesanan pelanggan yang datang langsung (walk-in).
Isi data pelanggan, detail layanan, total harga, dan DP yang diterima. Menu ini tetap tersedia untuk pesanan yang dibuat langsung oleh penjahit."""),
            ("Pembayaran & Nota", "payments", """
1. Pilih pesanan dari daftar.
2. Lihat **Total**, **DP wajib**, **Sudah dibayar**, dan **Sisa tagihan**.
3. Setelah uang diterima secara tunai atau transfer, pilih tipe pembayaran dan isi jumlah yang diterima.
4. Untuk pesanan **Menunggu DP**, catat DP. Pesanan baru masuk antrean setelah DP wajib terpenuhi.

Aturan: jumlah harus lebih dari 0 dan tidak melebihi sisa tagihan. **Pelunasan** harus sama dengan sisa tagihan. Untuk pesanan *Siap diambil*, klik **Catat pelunasan & serahkan pakaian**; status otomatis menjadi *Diambil*.
Nota tampil di bagian bawah. Klik **Unduh nota** untuk menyimpannya."""),
            ("Belum Lunas", "receipt_long", """
Menampilkan **Total tagihan** dan jumlah **pesanan belum lunas**, untuk memantau siapa yang masih harus membayar. Jika semua sudah dibayar, muncul tulisan *Semua pesanan lunas*."""),
            ("Lapor ke Admin", "campaign", """
Untuk meminta bantuan admin (admin tidak mengelola data usaha, hanya akun dan sistem).
1. Pilih **Jenis laporan**: Reset password pelanggan, Nonaktifkan akun pelanggan, Aktifkan kembali akun, Kendala teknis, atau Permintaan lain.
2. Pilih **akun pelanggan** yang dimaksud (untuk jenis yang menyangkut akun).
3. Tulis pesan atau keterangan.
4. Klik **Kirim laporan**.

Balasan admin muncul di **Laporan saya** dan lewat notifikasi. Untuk reset password, admin akan memberi password baru; sampaikan ke pelanggan dan minta ia menggantinya di **Akun Saya**."""),
            ("Akun Saya", "lock", """
Untuk mengganti password: isi password lama, password baru (minimal 6 karakter), ulangi password baru, lalu klik **Ganti password**."""),
        ],
        "faq": [
            ("Pelanggan lupa password, apa yang harus dilakukan?", "Kirim laporan jenis *Reset password pelanggan* lewat menu Lapor ke Admin. Admin akan membalas dengan password baru."),
            ("Pesanan tidak bisa dibuat.", "Periksa apakah kapasitas penuh (12 pesanan aktif) dan semua kolom wajib sudah terisi."),
            ("Pembayaran ditolak.", "Pastikan jumlah tidak melebihi sisa tagihan. Untuk Pelunasan, jumlah harus sama persis dengan sisa tagihan."),
        ],
    },
    "pelanggan": {
        "intro": "Panduan ini untuk **Pelanggan**: mengisi ukuran badan, memantau pesanan, dan melihat nota pembayaran.",
        "alur": ["Daftar akun dengan nomor HP.",
                 "Buat pesanan, isi detail, lalu pilih penjahit atau penugasan otomatis.",
                 "Tunggu penjahit mengonfirmasi harga dan DP wajib.",
                 "Bayar DP; penjahit mencatat pembayaran sebelum pengerjaan dimulai.",
                 "Pantau pengerjaan, lunasi tagihan, lalu ambil pakaian."],
        "bagian": [
            ("Ukuran saya", "straighten", """
Untuk mencatat ukuran tubuh agar penjahit bisa membuat pakaian yang pas.
1. Pilih **Jenis pakaian** (misalnya Kebaya, Kemeja, Gamis, Rok).
2. Isi ukuran dalam **cm**: lingkar dada, lingkar pinggang, lingkar pinggul, lebar bahu, panjang lengan, panjang baju/celana. Ketik angka atau pakai tombol **+** dan **-**.
3. Centang **Saya sudah cek ulang angka di atas**, terutama jika ukuran berbeda jauh dari ukuran lama.
4. Klik **Simpan ukuran**.

Ukuran yang tersimpan muncul di **Riwayat ukuran**.

Tips mengukur: gunakan pita ukur, kenakan pakaian tipis, jangan menarik pita terlalu kencang, dan perbarui ukuran yang sudah lebih dari 1 tahun."""),
            ("Pesanan & Nota", "shopping_cart", """
Untuk melihat permintaan pesanan, tagihan DP, status pengerjaan, pembayaran, dan nota. Buat pesanan melalui menu **Buat Pesanan** terlebih dahulu.
- **Pesanan aktif**: pesanan yang sedang dikerjakan.
- **Sisa tagihan**: pembayaran yang belum lunas.
- **Riwayat pesanan**: tahap pengerjaan (Diterima, Dipotong, Dijahit, Finishing, Siap diambil, Diambil), tanggal janji selesai, riwayat pembayaran, dan nota.

Anda mendapat notifikasi setiap tahap pengerjaan berpindah, dan saat pakaian siap diambil."""),
            ("Akun Saya", "lock", """
Menampilkan nama, peran, dan username (nomor HP Anda). Untuk mengganti password: isi password lama, password baru (minimal 6 karakter), ulangi password baru, lalu klik **Ganti password**."""),
        ],
        "faq": [
            ("Lupa password.", "Di halaman masuk, buka tab **Lupa Password**, isi nomor HP dan nama lengkap yang sama persis dengan saat mendaftar. Jika gagal, hubungi penjahit agar diteruskan ke admin."),
            ("Pesanan saya belum muncul.", "Periksa menu Pesanan & Nota. Jika baru dikirim, pesanan akan berstatus Menunggu konfirmasi."),
            ("Ukuran salah simpan.", "Isi ulang ukuran dan simpan lagi. Versi terbaru dipakai penjahit, versi lama tetap tercatat di riwayat."),
        ],
    },
    "admin": {
        "intro": "Panduan ini untuk **Admin**: mengelola akun, keamanan data, laporan dari penjahit, dan memantau aktivitas sistem.",
        "alur": ["Buat akun penjahit di menu **Akun**.",
                 "Tanggapi laporan penjahit di **Laporan**.",
                 "Lakukan **Backup** secara rutin.",
                 "Pantau aktivitas di **Log**."],
        "bagian": [
            ("Akun", "manage_accounts", """
Halaman pertama setelah masuk.
- **Kartu ringkasan**: akun aktif, laporan baru, file backup, dan aktivitas hari ini.
- **Buat akun penjahit**: isi Nama, Username, dan Password awal, lalu klik **Buat akun penjahit**.
- **Daftar akun pengguna**: menampilkan semua akun beserta peran dan username.
  - **Nonaktifkan**: akun tidak bisa dipakai masuk sampai diaktifkan kembali.
  - **Reset password**: klik, isi password baru, lalu **Simpan password**. Beritahu pengguna dan sarankan menggantinya di Akun Saya.

Akun admin tidak dapat dinonaktifkan."""),
            ("Backup & Restore", "backup", """
- Aplikasi membuat backup otomatis berkala. Kotak info menampilkan backup terakhir dan perkiraan berikutnya.
- **Buat backup sekarang**: menyimpan salinan database saat itu juga.
- **Pulihkan database**: pilih file backup, centang kotak persetujuan, lalu klik **Restore data dari backup ini**.
- **Unduh database**: mengunduh file database ke perangkat Anda.

**Perhatian:** restore menimpa seluruh data saat ini. Buat backup terlebih dahulu sebelum restore."""),
            ("Laporan", "inbox", """
Menampilkan laporan dari penjahit.
1. Buka laporan di **Daftar laporan**.
2. Untuk jenis *Reset password pelanggan*, sistem membuat password baru otomatis dan mengirimkannya di balasan.
3. Untuk *Nonaktifkan* atau *Aktifkan kembali akun*, aksi dijalankan otomatis saat Anda membalas.
4. Tulis catatan jika perlu, lalu kirim balasan. Penjahit menerima notifikasi.

Jika belum ada laporan, muncul tulisan *Belum ada laporan dari penjahit*."""),
            ("Log", "history", """
Menampilkan riwayat aktivitas sistem (siapa melakukan apa dan kapan), misalnya login, logout, reset password, dan backup. Berguna untuk pemantauan dan audit."""),
            ("Akun Saya", "lock", """
Untuk mengganti password admin: isi password lama, password baru (minimal 6 karakter), ulangi password baru, lalu klik **Ganti password**. Disarankan segera mengganti password bawaan."""),
        ],
        "faq": [
            ("Penjahit lupa password.", "Buka menu Akun, klik **Reset password** pada baris penjahit tersebut."),
            ("Data hilang atau rusak.", "Buka Backup & Restore, pilih backup terbaru, lalu lakukan restore."),
            ("Pelanggan minta reset password.", "Pelanggan menghubungi penjahit, penjahit mengirim laporan, lalu Anda membalasnya di menu Laporan."),
        ],
    },
}

def halaman_panduan(role):
    d = PANDUAN[role]
    st.markdown(d["intro"])
    st.markdown("#### Alur singkat")
    for i, s in enumerate(d["alur"], 1):
        st.markdown(f"{i}. {s}")
    st.markdown("#### Panduan per menu")
    for nama, ik, isi in d["bagian"]:
        with st.expander(f":material/{ik}: {nama}"):
            st.markdown(isi.strip())
    st.markdown("#### Pertanyaan yang sering muncul")
    for tanya, jawab in d["faq"]:
        with st.expander(tanya):
            st.markdown(jawab)



def sapaan_waktu():
    """Sapaan mengikuti waktu lokal komputer/server saat pesan disiapkan."""
    jam = datetime.now().hour
    if 5 <= jam < 11: return "Selamat pagi"
    if 11 <= jam < 15: return "Selamat siang"
    if 15 <= jam < 18: return "Selamat sore"
    return "Selamat malam"

def nomor_wa_valid(nomor):
    n = re.sub(r"\D", "", str(nomor or ""))
    if n.startswith("0"): n = "62" + n[1:]
    elif n.startswith("8"): n = "62" + n
    return n if n.startswith("62") and 9 <= len(n) <= 15 else ""

def pesan_wa_center(nama, konteks, jenis):
    sapaan = sapaan_waktu()
    nama = (nama or "Pelanggan").strip()
    pembuka = f"{sapaan}, {nama}."
    templates = {
      "Konfirmasi pesanan": f"{pembuka}\n\nTerima kasih telah memilih Jahitin ID. Pesanan {konteks} telah kami terima dan akan segera kami tindak lanjuti. Informasi perkembangan pesanan akan kami sampaikan melalui WhatsApp ini.\n\nTerima kasih atas kepercayaan Anda.\n\nJahitin ID",
      "Pesanan mulai dikerjakan": f"{pembuka}\n\nKami informasikan bahwa pesanan {konteks} saat ini telah memasuki tahap pengerjaan. Setiap detail akan kami upayakan sesuai spesifikasi yang telah disepakati.\n\nTerima kasih atas kepercayaan dan kesabaran Anda.\n\nJahitin ID",
      "Pembaruan status": f"{pembuka}\n\nKami ingin menyampaikan pembaruan mengenai pesanan {konteks}. Silakan hubungi kami apabila Anda memerlukan informasi lebih lanjut.\n\nTerima kasih.\n\nJahitin ID",
      "Pesanan selesai": f"{pembuka}\n\nDengan senang hati kami informasikan bahwa pesanan {konteks} telah selesai dikerjakan dan siap untuk proses pengambilan atau pengiriman. Silakan hubungi kami untuk mengatur proses penyerahannya.\n\nTerima kasih telah mempercayakan kebutuhan busana Anda kepada Jahitin ID.\n\nJahitin ID",
      "Pengingat pembayaran": f"{pembuka}\n\nKami ingin mengingatkan bahwa masih terdapat tagihan untuk pesanan {konteks}. Untuk informasi nominal dan metode pembayaran, silakan lihat rincian pada aplikasi atau hubungi admin kami.\n\nTerima kasih atas perhatian Anda.\n\nJahitin ID",
      "Perubahan jadwal": f"{pembuka}\n\nTerkait pesanan {konteks}, terdapat pembaruan mengenai estimasi pengerjaan. Mohon menghubungi kami agar informasi dan jadwal terbaru dapat kami sampaikan dengan jelas.\n\nKami mohon maaf atas ketidaknyamanannya dan berterima kasih atas pengertian Anda.\n\nJahitin ID",
      "Balasan bantuan": f"{pembuka}\n\nTerima kasih telah menghubungi Jahitin ID. Pesan Anda telah kami terima dan akan kami tindak lanjuti. Tim kami akan memberikan informasi lebih lanjut sesegera mungkin.\n\nHormat kami,\nJahitin ID",
      "Koordinasi penjahit": f"{pembuka}\n\nMohon periksa pembaruan pekerjaan {konteks} melalui aplikasi Jahitin ID. Apabila terdapat kendala atau hal yang perlu dikonfirmasi, silakan koordinasikan dengan admin.\n\nTerima kasih atas kerja samanya.\n\nJahitin ID"
    }
    return templates.get(jenis, templates["Pembaruan status"])


def _wa_chat_targets(role, user):
    """Kontak langsung berdasarkan penugasan pesanan; admin tetap mendapat akses pantau."""
    uid = int(user["id"])
    if role == "pelanggan":
        rows = q("""SELECT DISTINCT u.id,u.nama,u.hp,u.role
                    FROM pesanan p JOIN users u ON u.id=p.penjahit_id
                    WHERE p.pelanggan_id=? AND p.penjahit_id IS NOT NULL AND u.aktif=1
                    UNION
                    SELECT id,nama,hp,role FROM users WHERE role='admin' AND aktif=1
                    ORDER BY role,nama""", (uid,))
    elif role == "penjahit":
        rows = q("""SELECT DISTINCT u.id,u.nama,u.hp,u.role
                    FROM pesanan p JOIN users u ON u.id=p.pelanggan_id
                    WHERE p.penjahit_id=? AND u.aktif=1
                    UNION
                    SELECT id,nama,hp,role FROM users WHERE role='admin' AND aktif=1
                    ORDER BY role,nama""", (uid,))
    else:
        rows = q("""SELECT id,nama,hp,role FROM users
                    WHERE aktif=1 AND id<>? AND role IN ('pelanggan','penjahit')
                    ORDER BY role,nama""", (uid,))
    return [r for r in rows if int(r["id"]) != uid]

def _wa_templates(role, target_role, nama, konteks, order_id=None):
    sapaan = sapaan_waktu()
    nama = (nama or "Kak").strip()
    order_txt = f"pesanan #{int(order_id):04d}" if order_id else konteks
    if role == "pelanggan":
        return {
            "Menanyakan progres": f"{sapaan}, Kak {nama}. Saya ingin menanyakan perkembangan {order_txt}. Saat ini sudah sampai tahap apa, ya? Terima kasih atas informasinya.",
            "Menanyakan estimasi selesai": f"{sapaan}, Kak {nama}. Mohon informasi estimasi penyelesaian {order_txt}. Saya ingin menyesuaikan jadwal pengambilan. Terima kasih.",
            "Konsultasi model atau bahan": f"{sapaan}, Kak {nama}. Saya ingin berkonsultasi mengenai model atau bahan untuk {order_txt}. Apakah Kakak berkenan membantu memberikan saran?",
            "Konfirmasi ukuran": f"{sapaan}, Kak {nama}. Saya ingin memastikan kembali detail ukuran untuk {order_txt}. Mohon konfirmasi apabila ada bagian yang perlu saya periksa.",
            "Permintaan revisi": f"{sapaan}, Kak {nama}. Saya ingin mengajukan penyesuaian pada {order_txt}. Apakah memungkinkan untuk didiskusikan terlebih dahulu? Saya siap menjelaskan detail revisinya.",
            "Memberi informasi tambahan": f"{sapaan}, Kak {nama}. Saya ingin menyampaikan informasi tambahan terkait {order_txt}: [tuliskan informasi]. Mohon dipertimbangkan dalam proses pengerjaan. Terima kasih.",
            "Ucapan terima kasih": f"{sapaan}, Kak {nama}. Terima kasih atas informasi dan perhatian dalam pengerjaan {order_txt}. Saya menghargai waktu serta ketelitian Kakak."
        }
    if role == "penjahit":
        return {
            "Konfirmasi pesanan": f"{sapaan}, Kak {nama}. Kami mengonfirmasi bahwa {order_txt} telah kami terima. Kami akan memeriksa detail pesanan dan mengerjakannya sesuai kesepakatan.",
            "Pengerjaan dimulai": f"{sapaan}, Kak {nama}. Kami informasikan bahwa {order_txt} telah memasuki tahap pengerjaan. Kami akan menjaga kualitas dan menyesuaikan hasil dengan detail yang disepakati.",
            "Pembaruan progres": f"{sapaan}, Kak {nama}. Berikut pembaruan {order_txt}: [tuliskan tahap/progres]. Apabila ada hal yang ingin ditanyakan, silakan sampaikan melalui percakapan ini.",
            "Meminta konfirmasi ukuran": f"{sapaan}, Kak {nama}. Sebelum melanjutkan {order_txt}, kami ingin memastikan detail ukuran pada bagian [sebutkan bagian]. Mohon konfirmasinya agar hasil sesuai kebutuhan.",
            "Kendala pengerjaan": f"{sapaan}, Kak {nama}. Kami ingin menginformasikan adanya kendala pada {order_txt}, yaitu [jelaskan kendala]. Kami sedang mengupayakan solusi terbaik dan akan menyampaikan perkembangan berikutnya.",
            "Pesanan selesai": f"{sapaan}, Kak {nama}. Dengan senang hati kami informasikan bahwa {order_txt} telah selesai dikerjakan. Silakan koordinasikan waktu pengambilan atau penyerahan dengan kami.",
            "Menanggapi revisi": f"{sapaan}, Kak {nama}. Kami telah menerima permintaan revisi untuk {order_txt}. Kami akan meninjau detailnya dan mengonfirmasi tindak lanjut serta estimasi pengerjaan."
        }
    return {
        "Informasi pesanan": f"{sapaan}, Kak {nama}. Kami menghubungi terkait {order_txt}. [Tuliskan informasi yang perlu disampaikan]. Terima kasih.",
        "Penugasan penjahit": f"{sapaan}, Kak {nama}. Kami informasikan terdapat penugasan terkait {order_txt}. Mohon periksa detail dan tindak lanjut melalui aplikasi Jahitin ID.",
        "Pengingat pembaruan progres": f"{sapaan}, Kak {nama}. Mohon berikan pembaruan terkini untuk {order_txt} agar informasi kepada pelanggan tetap akurat. Terima kasih atas kerja samanya.",
        "Persetujuan atau tindak lanjut": f"{sapaan}, Kak {nama}. Terdapat hal terkait {order_txt} yang memerlukan tindak lanjut. Mohon periksa pemberitahuan dan detailnya melalui aplikasi Jahitin ID.",
        "Bantuan dan koordinasi": f"{sapaan}, Kak {nama}. Kami menindaklanjuti koordinasi terkait {order_txt}. Silakan sampaikan informasi atau kendala yang perlu kami bantu."
    }


def halaman_whatsapp_center(role):
    """Chat langsung pelanggan-penjahit dengan akses pantau dan tindak lanjut admin."""
    u = st.session_state.user
    uid = int(u["id"])
    st.markdown("""
    <div style="background:linear-gradient(115deg,#075e54,#128c7e);padding:20px 22px;border-radius:16px;color:white;margin:8px 0 16px">
      <div style="display:flex;align-items:center;gap:14px">
        <div style="background:#25D366;border-radius:50%;width:52px;height:52px;display:flex;align-items:center;justify-content:center;font-size:29px">●</div>
        <div><div style="font-size:23px;font-weight:800">Jahitin ID · Pusat Komunikasi</div>
        <div style="opacity:.92;font-size:13px">Pelanggan ↔ Penjahit · Admin dapat memantau dan membantu</div></div>
      </div>
    </div>""", unsafe_allow_html=True)
    if role in ("pelanggan", "penjahit"):
        st.success("Anda dapat menghubungi lawan transaksi secara langsung. Admin Jahitin ID juga mendapat notifikasi dan dapat melihat percakapan yang terkait dengan pesanan.")
    else:
        st.info("Mode admin: pilih pelanggan atau penjahit untuk ikut menangani percakapan. Pesan yang terhubung ke pesanan dapat dipantau oleh admin.")

    targets = _wa_chat_targets(role, u)
    direct_targets = [r for r in targets if r["role"] != "admin"]
    if role == "pelanggan" and not direct_targets:
        st.warning("Belum ada penjahit yang tercatat pada pesanan akun ini. Setelah pesanan dibuat dan penjahit ditetapkan, kontak penjahit akan muncul di sini. Untuk sementara Anda tetap dapat menghubungi admin.")
    elif role == "penjahit" and not direct_targets:
        st.warning("Belum ada pelanggan dengan pesanan yang ditugaskan kepada akun ini. Kontak pelanggan akan muncul setelah pesanan ditetapkan oleh sistem/admin.")
    if not targets:
        st.warning("Belum ada kontak yang dapat dihubungi.")
        return

    labels = {f"{r['role'].title()} · {r['nama']}": r for r in targets}
    selected_label = st.selectbox("Pilih kontak", list(labels), key=f"komunikasi_target_{role}")
    target = labels[selected_label]
    target_id = int(target["id"])

    order_rows = []
    if role == "pelanggan" and target["role"] == "penjahit":
        order_rows = q("SELECT id,jenis,status FROM pesanan WHERE pelanggan_id=? AND penjahit_id=? ORDER BY id DESC", (uid,target_id))
    elif role == "penjahit" and target["role"] == "pelanggan":
        order_rows = q("SELECT id,jenis,status FROM pesanan WHERE pelanggan_id=? AND penjahit_id=? ORDER BY id DESC", (target_id,uid))
    elif role == "admin":
        if target["role"] == "pelanggan":
            order_rows = q("SELECT id,jenis,status FROM pesanan WHERE pelanggan_id=? ORDER BY id DESC", (target_id,))
        else:
            order_rows = q("SELECT id,jenis,status FROM pesanan WHERE penjahit_id=? ORDER BY id DESC", (target_id,))
    order_choice = None
    if order_rows:
        order_map = {f"#{r['id']:04d} · {r['jenis']} · {r['status']}": r for r in order_rows}
        order_labels = list(order_map)
        # Percakapan pelanggan-penjahit wajib terhubung ke pesanan agar admin
        # selalu memiliki akses pantau pada ruang komunikasi yang sama.
        allow_general = role == "admin" or target["role"] == "admin"
        choices = order_labels + (["Percakapan umum"] if allow_general else [])
        order_label = st.selectbox("Percakapan terkait pesanan", choices, index=0,
                                   key=f"komunikasi_order_{role}_{target_id}")
        if order_label != "Percakapan umum":
            order_choice = order_map[order_label]
    else:
        st.caption("Percakapan umum. Tidak ada pesanan yang dapat dikaitkan dengan kontak ini.")

    tab_chat, tab_wa = st.tabs(["💬 Chat di Jahitin ID", "🟢 Lanjutkan ke WhatsApp"])
    with tab_chat:
        st.markdown("#### Percakapan")
        if order_choice:
            order_id = int(order_choice["id"])
            # Semua pesan dalam pesanan yang sama terlihat oleh pelanggan, penjahit, dan admin.
            run("UPDATE chat_messages SET read_at=? WHERE order_id=? AND recipient_id=? AND read_at IS NULL",
                (datetime.now().isoformat(timespec="minutes"), order_id, uid))
            messages = q("""SELECT m.*,s.nama AS sender_name FROM chat_messages m
                            JOIN users s ON s.id=m.sender_id WHERE m.order_id=?
                            ORDER BY m.id DESC LIMIT 150""", (order_id,))
            thread_key = f"order:{order_id}"
            st.caption(f"Ruang komunikasi bersama untuk pesanan #{order_id:04d}. Pelanggan, penjahit terkait, dan admin dapat melihat percakapan ini.")
        else:
            pair = f"pair:{min(uid,target_id)}:{max(uid,target_id)}"
            run("UPDATE chat_messages SET read_at=? WHERE sender_id=? AND recipient_id=? AND read_at IS NULL",
                (datetime.now().isoformat(timespec="minutes"), target_id, uid))
            messages = q("""SELECT m.*,s.nama AS sender_name FROM chat_messages m
                            JOIN users s ON s.id=m.sender_id
                            WHERE (m.sender_id=? AND m.recipient_id=?) OR (m.sender_id=? AND m.recipient_id=?)
                            ORDER BY m.id DESC LIMIT 100""", (uid,target_id,target_id,uid))
            thread_key = pair
            st.caption("Percakapan umum antara dua akun. Untuk akses admin bersama, pilih percakapan yang terkait dengan pesanan.")
        messages.reverse()
        if not messages:
            st.info("Belum ada pesan. Mulai percakapan dengan menyampaikan keperluan Anda.")
        for msg in messages:
            mine = int(msg["sender_id"]) == uid
            with st.chat_message("user" if mine else "assistant"):
                st.markdown(f"**{msg['sender_name']}** · {msg['created_at']}")
                st.write(msg["body"])
        with st.form(f"form_chat_{role}_{target_id}_{order_choice['id'] if order_choice else 'umum'}", clear_on_submit=True):
            body = st.text_area("Tulis pesan", placeholder="Tulis pesan atau balasan di sini…", height=100)
            send = st.form_submit_button("Kirim pesan", type="primary", use_container_width=True)
        if send:
            if not body.strip():
                st.warning("Pesan belum diisi.")
            else:
                order_id = int(order_choice["id"]) if order_choice else None
                now = datetime.now().isoformat(timespec="minutes")
                run("INSERT INTO chat_messages(sender_id,recipient_id,order_id,body,created_at,thread_key) VALUES(?,?,?,?,?,?)",
                    (uid,target_id,order_id,body.strip(),now,thread_key))
                try:
                    notif(target_id, f"Pesan baru dari {u.get('nama','Pengguna')} terkait komunikasi Jahitin ID.")
                except Exception:
                    pass
                # Admin mendapat akses pemberitahuan untuk percakapan langsung terkait pesanan.
                if order_id:
                    for adm in q("SELECT id FROM users WHERE role='admin' AND aktif=1 AND id NOT IN (?,?)", (uid,target_id)):
                        try:
                            notif(adm["id"], f"Percakapan baru/pembaruan pada pesanan #{order_id:04d} dari {u.get('nama','Pengguna')}. Buka WhatsApp Center untuk memantau dan membantu.")
                        except Exception:
                            pass
                st.success("Pesan berhasil disimpan. Penerima dan admin terkait mendapat notifikasi.")
                st.rerun()
        st.caption("Pesan terkait pesanan menjadi satu ruang percakapan bersama; admin dapat ikut membalas tanpa memutus komunikasi langsung pelanggan dan penjahit.")

    with tab_wa:
        st.markdown("#### Siapkan pesan WhatsApp")
        if order_choice:
            konteks = f"pesanan #{int(order_choice['id']):04d} ({order_choice['jenis']})"
            order_id = order_choice["id"]
        else:
            konteks = "keperluan komunikasi"
            order_id = None
        templates = _wa_templates(role, target["role"], target["nama"], konteks, order_id)
        template_name = st.selectbox("Pilih keperluan", list(templates), key=f"komunikasi_template_{role}_{target_id}")
        draft = st.text_area("Pratinjau pesan (boleh diedit)", value=templates[template_name],
                             height=220, key=f"komunikasi_draft_{role}_{target_id}_{template_name}")
        phone = nomor_wa_valid(target.get("hp"))
        if phone:
            st.link_button("🟢 Buka WhatsApp", f"https://wa.me/{phone}?text={quote(draft)}",
                           type="primary", use_container_width=True)
            st.caption("WhatsApp membuka chat langsung ke kontak terpilih. Admin tetap mendapat akses pantau melalui chat internal Jahitin ID, bukan membaca pesan WhatsApp eksternal.")
        else:
            st.error("Nomor WhatsApp penerima belum valid. Minta penerima memperbarui nomor melalui menu Akun Saya.")
        st.info("Pesan WhatsApp disiapkan untuk diperiksa dan dikirim oleh pengguna. Balasan WhatsApp tidak otomatis tersimpan di chat internal.")

    if role == "admin":
        with st.expander("🔎 Pantauan percakapan pesanan", expanded=True):
            threads = q("""SELECT DISTINCT p.id,p.jenis,p.pelanggan_id,p.penjahit_id,
                                  cp.nama AS nama_pelanggan,pj.nama AS nama_penjahit
                           FROM pesanan p JOIN chat_messages m ON m.order_id=p.id
                           LEFT JOIN users cp ON cp.id=p.pelanggan_id
                           LEFT JOIN users pj ON pj.id=p.penjahit_id
                           ORDER BY p.id DESC LIMIT 100""")
            if not threads:
                st.info("Belum ada percakapan yang terkait dengan pesanan.")
            else:
                thread_opts = {f"#{r['id']:04d} · {r['nama_pelanggan'] or 'Pelanggan'} ↔ {r['nama_penjahit'] or 'Penjahit belum ditetapkan'} · {r['jenis']}": r for r in threads}
                chosen = st.selectbox("Pilih percakapan untuk dipantau", list(thread_opts), key="admin_monitor_thread")
                tr = thread_opts[chosen]
                monitor_msgs = q("""SELECT m.*,s.nama AS sender_name,r.nama AS recipient_name
                                    FROM chat_messages m JOIN users s ON s.id=m.sender_id
                                    JOIN users r ON r.id=m.recipient_id
                                    WHERE m.order_id=? ORDER BY m.id DESC LIMIT 150""", (tr["id"],))
                monitor_msgs.reverse()
                for mm in monitor_msgs:
                    st.markdown(f"**{mm['sender_name']} → {mm['recipient_name']}** · {mm['created_at']}")
                    st.write(mm["body"])
                    st.divider()
                st.caption("Admin dapat membalas dengan memilih salah satu pihak terkait pada pilihan kontak di bagian atas, lalu mengirim pesan dengan pesanan yang sama.")

def penjahit():
    m = menu(
        [
            "Panduan Penggunaan", "Ringkasan", "Papan Kerja", "Dashboard",
            "Pesanan Masuk", "Riwayat Pesanan", "Pelanggan & Ukuran", "Pesanan",
            "Pembayaran & Nota", "Belum Lunas", "Biaya & Perubahan",
            "Lapor ke Admin", "WhatsApp Center", "Akun Saya"
        ],
        {
            "Ringkasan": "home",
            "Papan Kerja": "view_kanban",
            "Dashboard": "dashboard",
            "Pesanan Masuk": "inbox",
            "Riwayat Pesanan": "history",
            "Pelanggan & Ukuran": "group",
            "Pesanan": "shopping_cart",
            "Pembayaran & Nota": "payments",
            "Belum Lunas": "receipt_long",
            "Biaya & Perubahan": "request_quote",
            "Lapor ke Admin": "campaign",
            "WhatsApp Center": "chat",
            "Panduan Penggunaan": "help",
            "Akun Saya": "lock"
        }
    )

    u = st.session_state.user
    ps = pesanan_lengkap("p.penjahit_id=?", (u["id"],))
    # Pengingat sekali saat pakaian sudah siap diambil selama 7 hari.
    for _p in ps:
        if _p["status"] == "Siap diambil" and _p.get("tanggal_siap") and not _p.get("pengingat_ambil_pada"):
            try:
                _siap = datetime.fromisoformat(_p["tanggal_siap"])
                if datetime.now() - _siap >= timedelta(days=7):
                    notif(_p["pelanggan_id"], f"Pengingat: pesanan {_p['jenis']} sudah siap diambil selama 7 hari. Silakan hubungi penjahit untuk pengaturan pengambilan.")
                    run("UPDATE pesanan SET pengingat_ambil_pada=? WHERE id=?", (datetime.now().isoformat(timespec="minutes"), _p["id"]))
                    flash(f"Pesanan #{_p['id']:04d} belum diambil selama 7 hari. Hubungi pelanggan untuk tindak lanjut.", "warning")
            except Exception:
                pass
    judul(m)

    if m == "Panduan Penggunaan":
        return halaman_panduan("penjahit")
    if m == "WhatsApp Center":
        return halaman_whatsapp_center("penjahit")

    if m == "Akun Saya":
        return halaman_akun()

    # ======================================================
    # PESANAN MASUK DARI PELANGGAN
    # ======================================================
    if m == "Pesanan Masuk":
        masuk = pesanan_lengkap(
            "p.penjahit_id=? AND p.status NOT IN ('Diambil','Dibatalkan','Ditolak (penuh)','Dioper ke teman')",
            (u["id"],)
        )
        st.markdown("#### Pesanan & tindakan penjahit")
        st.caption("Semua tahap dikelola dari sini: konfirmasi permintaan, DP, pengerjaan, sampai pelunasan.")
        if not masuk:
            st.info("Belum ada pesanan aktif yang ditugaskan kepada akun ini.")
        for o in masuk:
            with st.container(border=True):
                st.markdown(f"**#{o['id']:04d} · {o['pelanggan']}**")
                st.write(o["jenis"])
                st.caption(f"Tanggal permintaan: {o['dibuat'] or '-'} · Target selesai: {o['tgl_selesai']}")
                if o["catatan"]:
                    with st.expander("Lihat detail pesanan"):
                        st.text(o["catatan"])
                        if o["foto"]:
                            st.image(o["foto"], width=220)
                if o["status"] == "Menunggu konfirmasi":
                    with st.form(f"konfirmasi_harga_{o['id']}"):
                        total_baru = st.number_input(
                            "Total harga yang disepakati (Rp)",
                            min_value=1, step=10000, value=100000,
                            key=f"total_konfirmasi_{o['id']}"
                        )
                        dp_baru = st.number_input(
                            "DP wajib (Rp)",
                            min_value=1, max_value=int(total_baru),
                            step=10000, value=min(50000, int(total_baru)),
                            key=f"dp_konfirmasi_{o['id']}"
                        )
                        setuju = st.form_submit_button("Kirim tagihan dan DP", type="primary")
                    if setuju:
                        if dp_baru <= 0 or dp_baru > total_baru:
                            st.error("DP harus lebih dari Rp0 dan tidak boleh melebihi total harga.")
                        else:
                            run(
                                "UPDATE pesanan SET total=?, dp_wajib=?, status='Menunggu DP' WHERE id=? AND penjahit_id=?",
                                (int(total_baru), int(dp_baru), o["id"], u["id"])
                            )
                            notif(
                                o["pelanggan_id"],
                                f"Penjahit {u['nama']} mengonfirmasi pesanan {o['jenis']}. Total {rp(total_baru)}; DP wajib {rp(dp_baru)}. Silakan bayar secara tunai/transfer, lalu penjahit akan mencatat pembayaran di aplikasi."
                            )
                            catat(f"kirim tagihan pesanan {o['id']}")
                            flash(f"Tagihan pesanan #{o['id']:04d} berhasil dikirim ke pelanggan.")
                            st.rerun()
                elif o["status"] == "Menunggu DP":
                    st.info(f"Menunggu DP. Total {rp(o['total'])}, DP wajib {rp(o['dp_wajib'])}, sudah tercatat {rp(o['dibayar'])}.")
                    with st.form(f"konfirmasi_dp_{o['id']}"):
                        st.caption("Mode praktik: penjahit mencatat pembayaran yang diterima (transfer/tunai/simulasi).")
                        jumlah_dp = st.number_input("Jumlah DP diterima (Rp)", min_value=1, max_value=max(1, int(o["sisa"])), value=min(int(o["dp_wajib"]-o["dibayar"]), int(o["sisa"])) if o["sisa"] > 0 else 1, step=10000)
                        tipe_dp = st.selectbox("Metode", ["Transfer", "Tunai", "Simulasi"], key=f"tipe_dp_{o['id']}")
                        ok_dp = st.form_submit_button("Konfirmasi DP Diterima", type="primary")
                    if ok_dp:
                        if jumlah_dp <= 0 or jumlah_dp > o["sisa"]:
                            st.error("Nominal pembayaran tidak valid.")
                        else:
                            catat_bayar(o, int(jumlah_dp), tipe_dp)
                            st.rerun()
                elif o["status"] in STATUS:
                    st.write(f"**Status saat ini:** {o['status']}")
                    if o["status"] == "Diterima":
                        st.caption("DP sudah dikonfirmasi. Pesanan siap mulai dikerjakan.")
                    elif o["status"] == "Siap diambil":
                        st.caption("Jahitan selesai. Catat pelunasan pada bagian Pembayaran & Nota di bawah.")
                    else:
                        st.caption("Perbarui tahap pengerjaan setelah pekerjaan pada tahap ini selesai.")
                    idx_status = STATUS.index(o["status"])
                    if idx_status < STATUS.index("Siap diambil"):
                        if st.button(f"Lanjutkan ke: {STATUS[idx_status+1]}", key=f"lanjut_pesanan_{o['id']}", type="primary"):
                            ubah_status(o, STATUS[idx_status+1])
                            st.rerun()
                    elif o["status"] == "Siap diambil":
                        st.info(f"Sisa tagihan: {rp(o['sisa'])}. Buka menu Pembayaran & Nota untuk mencatat pelunasan dan serah terima.")
        return

    # ======================================================
    # BIAYA PRODUKSI, PERUBAHAN HARGA, DAN PENYERAHAN PESANAN
    # ======================================================
    if m == "Biaya & Perubahan":
        st.markdown("#### Pemberitahuan keterlambatan pengerjaan")
        opsi_tenggat = [x for x in ps if x["status"] in STATUS[:4]]
        if opsi_tenggat:
            with st.form("form_usulan_keterlambatan"):
                p_telat = st.selectbox("Pesanan yang mengalami kendala", opsi_tenggat, format_func=lambda x: f"#{x['id']:04d} · {x['pelanggan']} · {x['jenis']}")
                alasan_telat = st.text_area("Alasan keterlambatan", placeholder="Contoh: bahan utama terlambat datang.")
                kirim_telat = st.form_submit_button("Kirim pemberitahuan kepada pelanggan")
            if kirim_telat:
                if not alasan_telat.strip():
                    st.error("Tuliskan alasan keterlambatan.")
                elif q("SELECT 1 FROM perubahan_tenggat WHERE pesanan_id=? AND status='Menunggu keputusan pelanggan'", (p_telat["id"],)):
                    st.warning("Masih ada usulan perubahan tenggat yang menunggu keputusan pelanggan.")
                else:
                    run("INSERT INTO perubahan_tenggat(pesanan_id,penjahit_id,pelanggan_id,target_awal,alasan,status,dibuat_pada) VALUES(?,?,?,?,?,'Menunggu keputusan pelanggan',?)", (p_telat["id"],u["id"],p_telat["pelanggan_id"],p_telat["tgl_selesai"],alasan_telat.strip(),datetime.now().isoformat(timespec="minutes")))
                    notif(p_telat["pelanggan_id"], f"Penjahit menginformasikan kendala pengerjaan pesanan #{p_telat['id']}: {alasan_telat.strip()}. Silakan buka menu Bantuan & Revisi untuk menyetujui tanggal baru atau mengajukan pembatalan.")
                    catat(f"usulan perubahan tenggat pesanan {p_telat['id']}")
                    flash("Pemberitahuan keterlambatan dikirim kepada pelanggan.")
                    st.rerun()
        else:
            st.caption("Tidak ada pesanan aktif yang memerlukan perubahan estimasi.")
        st.divider()
        st.markdown("#### Permintaan pembatalan pelanggan")
        perm_batal = q("SELECT b.*,p.jenis,u.nama pelanggan FROM pembatalan b JOIN pesanan p ON p.id=b.pesanan_id LEFT JOIN users u ON u.id=p.pelanggan_id WHERE p.penjahit_id=? AND b.status='Menunggu' ORDER BY b.id DESC", (u["id"],))
        if not perm_batal:
            st.caption("Tidak ada permintaan pembatalan yang menunggu keputusan.")
        for pb in perm_batal:
            with st.container(border=True):
                st.write(f"**#{pb['pesanan_id']:04d} · {pb['pelanggan']} · {pb['jenis']}**")
                st.write(pb["alasan"] or "Tidak ada alasan tambahan.")
                cb = st.columns(2)
                if cb[0].button("Setujui pembatalan", key=f"setuju_batal_{pb['id']}", type="primary"):
                    run("UPDATE pembatalan SET status='Disetujui',diputuskan_pada=? WHERE id=?", (datetime.now().isoformat(timespec="minutes"),pb["id"]))
                    run("UPDATE pesanan SET status='Dibatalkan' WHERE id=?", (pb["pesanan_id"],))
                    _pel = q("SELECT pelanggan_id FROM pesanan WHERE id=?", (pb["pesanan_id"],))
                    if _pel: notif(_pel[0]["pelanggan_id"], f"Pembatalan pesanan #{pb['pesanan_id']} disetujui penjahit. Penjahit akan menghubungi Anda terkait perhitungan dan refund bila ada.")
                    catat(f"setujui pembatalan pesanan {pb['pesanan_id']}")
                    st.rerun()
                if cb[1].button("Tolak pembatalan", key=f"tolak_batal_{pb['id']}"):
                    run("UPDATE pembatalan SET status='Ditolak',diputuskan_pada=? WHERE id=?", (datetime.now().isoformat(timespec="minutes"),pb["id"]))
                    _pel = q("SELECT pelanggan_id FROM pesanan WHERE id=?", (pb["pesanan_id"],))
                    if _pel: notif(_pel[0]["pelanggan_id"], f"Permintaan pembatalan pesanan #{pb['pesanan_id']} belum disetujui. Silakan hubungi penjahit untuk pembahasan lebih lanjut.")
                    catat(f"tolak pembatalan pesanan {pb['pesanan_id']}")
                    st.rerun()
        st.divider()
        st.markdown("#### Pencatatan refund manual")
        batal_disetujui = q("SELECT b.pesanan_id,p.jenis,u.nama pelanggan,COALESCE((SELECT SUM(jumlah) FROM bayar WHERE pesanan_id=p.id AND COALESCE(tipe,'') NOT LIKE 'Simulasi%'),0) dibayar FROM pembatalan b JOIN pesanan p ON p.id=b.pesanan_id LEFT JOIN users u ON u.id=p.pelanggan_id WHERE p.penjahit_id=? AND b.status='Disetujui' ORDER BY b.id DESC", (u["id"],))
        belum_refund = [x for x in batal_disetujui if not q("SELECT 1 FROM refund WHERE pesanan_id=?", (x["pesanan_id"],)) and x["dibayar"] > 0]
        if belum_refund:
            pr = st.selectbox("Pesanan yang perlu refund", belum_refund, format_func=lambda x: f"#{x['pesanan_id']} · {x['pelanggan']} · dibayar {rp(x['dibayar'])}", key="pilih_refund")
            with st.form(f"form_refund_{pr['pesanan_id']}"):
                jumlah_refund = st.number_input("Jumlah refund (Rp)", min_value=0, max_value=int(pr["dibayar"]), value=int(pr["dibayar"]), step=1000)
                metode_refund = st.selectbox("Metode refund", ["Transfer", "Tunai", "Metode lain"])
                referensi_refund = st.text_input("Referensi/bukti transaksi (opsional)")
                catatan_refund = st.text_input("Catatan (opsional)")
                simpan_refund = st.form_submit_button("Catat refund", type="primary")
            if simpan_refund:
                if jumlah_refund <= 0 or jumlah_refund > pr["dibayar"]:
                    st.error("Jumlah refund harus lebih dari nol dan tidak melebihi pembayaran nyata.")
                else:
                    run("INSERT INTO refund(pesanan_id,jumlah,metode,tanggal,referensi,catatan,dicatat_oleh,dibuat_pada) VALUES(?,?,?,?,?,?,?,?)", (pr["pesanan_id"],int(jumlah_refund),metode_refund,str(date.today()),referensi_refund.strip(),catatan_refund.strip(),u["id"],datetime.now().isoformat(timespec="minutes")))
                    _pel = q("SELECT pelanggan_id FROM pesanan WHERE id=?", (pr["pesanan_id"],))
                    if _pel: notif(_pel[0]["pelanggan_id"], f"Refund sebesar {rp(jumlah_refund)} untuk pesanan #{pr['pesanan_id']} telah dicatat penjahit.")
                    catat(f"catat refund pesanan {pr['pesanan_id']} sebesar {jumlah_refund}")
                    flash("Refund berhasil dicatat. Riwayat pembayaran asli tetap tersimpan.")
                    st.rerun()
        else:
            st.caption("Belum ada refund yang perlu dicatat.")
        st.divider()
        st.markdown("#### Jika penjahit tidak dapat melanjutkan pesanan")
        bisa_dibatalkan_penjahit = [x for x in ps if x["status"] in STATUS[:4]]
        if bisa_dibatalkan_penjahit:
            with st.form("form_penjahit_batal_pesanan"):
                p_batal_pj = st.selectbox("Pilih pesanan", bisa_dibatalkan_penjahit, format_func=lambda x: f"#{x['id']:04d} · {x['pelanggan']} · {x['jenis']}")
                alasan_batal_pj = st.text_area("Alasan tidak dapat melanjutkan pesanan")
                dana_dikembalikan = st.checkbox("Saya sudah mengembalikan seluruh pembayaran nyata pelanggan (jika ada).")
                konfirmasi_batal_pj = st.form_submit_button("Batalkan pesanan dan catat refund penuh", type="primary")
            if konfirmasi_batal_pj:
                pembayaran_nyata = q("SELECT COALESCE(SUM(jumlah),0) n FROM bayar WHERE pesanan_id=? AND COALESCE(tipe,'') NOT LIKE 'Simulasi%'", (p_batal_pj["id"],))[0]["n"]
                if not alasan_batal_pj.strip():
                    st.error("Alasan pembatalan wajib diisi.")
                elif pembayaran_nyata > 0 and not dana_dikembalikan:
                    st.error("Konfirmasi bahwa dana pelanggan sudah dikembalikan sebelum mencatat refund.")
                else:
                    run("UPDATE pesanan SET status='Dibatalkan' WHERE id=? AND penjahit_id=?", (p_batal_pj["id"],u["id"]))
                    run("INSERT INTO pembatalan(pesanan_id,pemohon,alasan,status,dibuat_pada,diputuskan_pada) VALUES(?,'Penjahit',?,'Disetujui',?,?)", (p_batal_pj["id"],alasan_batal_pj.strip(),datetime.now().isoformat(timespec="minutes"),datetime.now().isoformat(timespec="minutes")))
                    if pembayaran_nyata > 0:
                        run("INSERT INTO refund(pesanan_id,jumlah,metode,tanggal,catatan,dicatat_oleh,dibuat_pada) VALUES(?,?,?,?,?,?,?)", (p_batal_pj["id"],int(pembayaran_nyata),"Pengembalian penuh",str(date.today()),"Refund penuh karena penjahit tidak dapat melanjutkan pesanan.",u["id"],datetime.now().isoformat(timespec="minutes")))
                    notif(p_batal_pj["pelanggan_id"], f"Pesanan #{p_batal_pj['id']} dibatalkan karena penjahit tidak dapat melanjutkan. Refund penuh sebesar {rp(pembayaran_nyata)} dicatat bila ada pembayaran nyata.")
                    catat(f"penjahit membatalkan pesanan {p_batal_pj['id']} dan mencatat refund penuh")
                    flash("Pesanan dibatalkan. Riwayat pembayaran tetap tersimpan dan refund tercatat.", "warning")
                    st.rerun()
        else:
            st.caption("Tidak ada pesanan aktif dalam tahap pengerjaan.")
        st.divider()
        st.markdown("#### Permintaan perubahan ukuran")
        perm_uk = q("SELECT z.*,u.nama pelanggan FROM perubahan_ukuran z LEFT JOIN users u ON u.id=z.pelanggan_id WHERE z.penjahit_id=? AND z.status='Menunggu pemeriksaan' ORDER BY z.id DESC", (u["id"],))
        if not perm_uk:
            st.caption("Tidak ada perubahan ukuran yang menunggu pemeriksaan.")
        for pu in perm_uk:
            with st.container(border=True):
                st.write(f"**#{pu['pesanan_id']:04d} · {pu['pelanggan']}**")
                st.caption(f"Diajukan: {pu['diajukan_pada']}")
                st.write(pu["ukuran_baru"])
                if st.button("Konfirmasi perubahan ukuran", key=f"setuju_ukuran_{pu['id']}", type="primary"):
                    run("UPDATE perubahan_ukuran SET status='Disetujui penjahit',diputuskan_pada=? WHERE id=? AND penjahit_id=?", (datetime.now().isoformat(timespec="minutes"),pu["id"],u["id"]))
                    run("UPDATE pesanan SET catatan=COALESCE(catatan,'') || ? WHERE id=?", ("\nPERUBAHAN UKURAN DISETUJUI: " + pu["ukuran_baru"],pu["pesanan_id"]))
                    notif(pu["pelanggan_id"], f"Perubahan ukuran pesanan #{pu['pesanan_id']} telah diperiksa dan disetujui penjahit.")
                    catat(f"setujui perubahan ukuran pesanan {pu['pesanan_id']}")
                    st.rerun()
        st.divider()
        st.markdown("#### Catatan biaya produksi")
        opsi_ops = [x for x in ps if x["status"] not in BATAL]
        if not opsi_ops:
            st.info("Belum ada pesanan yang dapat dikelola.")
            return
        p_ops = st.selectbox("Pilih pesanan", opsi_ops, format_func=lambda x: f"#{x['id']:04d} · {x['pelanggan']} · {x['jenis']}", key="ops_pesanan")
        st.caption("Foto nota/struk bersifat opsional. Penjahit boleh langsung mencatat rincian biaya agar lebih cepat.")
        with st.form(f"biaya_produksi_{p_ops['id']}"):
            tahap_biaya = st.selectbox("Jenis catatan", ["Estimasi", "Aktual"], key=f"biaya_tahap_{p_ops['id']}")
            item_biaya = st.text_input("Nama bahan/biaya", placeholder="Contoh: kain katun, resleting, benang")
            kategori_biaya = st.selectbox("Kategori", ["Bahan", "Tenaga kerja", "Aksesori", "Lainnya"])
            sumber_bahan = st.selectbox("Sumber", ["Penjahit", "Pelanggan"])
            cbi = st.columns(3)
            qty_biaya = cbi[0].number_input("Jumlah", min_value=0.1, value=1.0, step=0.5)
            satuan_biaya = cbi[1].selectbox("Satuan", ["pcs", "meter", "yard", "paket", "jam", "lainnya"])
            harga_biaya = cbi[2].number_input("Harga per satuan (Rp)", min_value=0, step=1000)
            catatan_biaya = st.text_input("Catatan (opsional)")
            bukti_biaya = st.file_uploader("Foto nota/struk (opsional)", type=["png", "jpg", "jpeg"], key=f"bukti_biaya_{p_ops['id']}")
            simpan_biaya = st.form_submit_button("Simpan catatan biaya", type="primary")
        if simpan_biaya:
            if not item_biaya.strip():
                st.error("Masukkan nama bahan atau biaya.")
            else:
                _total_biaya = int(round(qty_biaya * harga_biaya))
                run("INSERT INTO biaya_produksi(pesanan_id,jenis_biaya,item,qty,satuan,harga_satuan,total,tahap,sumber_bahan,tanggal,catatan,bukti,dibuat_oleh,dibuat_pada) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (p_ops["id"], kategori_biaya, item_biaya.strip(), qty_biaya, satuan_biaya, int(harga_biaya), _total_biaya, tahap_biaya, sumber_bahan, str(date.today()), catatan_biaya.strip(), bukti_biaya.getvalue() if bukti_biaya else None, u["id"], datetime.now().isoformat(timespec="minutes")))
                catat(f"catat biaya {tahap_biaya.lower()} pesanan {p_ops['id']}")
                notif(p_ops["pelanggan_id"], f"Penjahit sedang memperbarui catatan operasional pesanan {p_ops['jenis']}. Rincian harga yang disepakati tetap dapat dilihat pada riwayat perubahan harga.")
                flash("Catatan biaya produksi berhasil disimpan.")
                st.rerun()
        biaya_rows = q("SELECT * FROM biaya_produksi WHERE pesanan_id=? ORDER BY id DESC", (p_ops["id"],))
        if biaya_rows:
            st.markdown("#### Riwayat biaya")
            st.dataframe([{ "Tanggal": x["tanggal"], "Tahap": x["tahap"], "Kategori": x["jenis_biaya"], "Item": x["item"], "Sumber": x["sumber_bahan"], "Jumlah": x["qty"], "Total": rp(x["total"]) } for x in biaya_rows], use_container_width=True, hide_index=True)
        st.divider()
        st.markdown("#### Perubahan harga dengan persetujuan WhatsApp")
        st.caption("Hubungi pelanggan melalui WhatsApp terlebih dahulu. Catat perubahan hanya setelah pelanggan menyetujui. Jahitin ID menyimpan catatan yang dimasukkan penjahit; sistem tidak memverifikasi percakapan WhatsApp secara otomatis.")
        st.link_button("Hubungi pelanggan via WhatsApp", wa(p_ops["pelanggan_hp"], f"Halo {p_ops['pelanggan']}, ada penyesuaian pada pesanan {p_ops['jenis']}. Kami ingin menjelaskan kebutuhan tambahan dan biaya sebelum melanjutkan. Apakah berkenan kami informasikan rinciannya?"), icon=":material/chat:")
        with st.form(f"harga_baru_{p_ops['id']}"):
            alasan_harga = st.text_area("Alasan tambahan biaya")
            tambahan_harga = st.number_input("Tambahan biaya (Rp)", min_value=1, step=5000)
            bukti_setuju = st.text_area("Bukti/catatan persetujuan pelanggan di WhatsApp", placeholder="Contoh: pelanggan membalas 'setuju' pada 17/12/2026 pukul 20.15")
            konfirmasi_wa = st.checkbox("Saya sudah menghubungi pelanggan melalui WhatsApp dan pelanggan menyetujui perubahan harga ini.")
            simpan_harga = st.form_submit_button("Catat persetujuan dan perbarui harga", type="primary")
        if simpan_harga:
            if not alasan_harga.strip() or not bukti_setuju.strip() or not konfirmasi_wa:
                st.error("Lengkapi alasan, bukti/catatan persetujuan, dan konfirmasi WhatsApp.")
            else:
                harga_lama = int(p_ops["total"]); harga_baru = harga_lama + int(tambahan_harga)
                waktu_setuju = datetime.now().isoformat(timespec="minutes")
                run("INSERT INTO perubahan_harga(pesanan_id,harga_lama,tambahan,harga_baru,alasan,metode_persetujuan,status_persetujuan,waktu_persetujuan,bukti_persetujuan,dicatat_oleh,dibuat_pada) VALUES(?,?,?,?,?,'WhatsApp','Disetujui (dicatat penjahit)',?,?,?,?)",
                    (p_ops["id"], harga_lama, int(tambahan_harga), harga_baru, alasan_harga.strip(), waktu_setuju, bukti_setuju.strip(), u["id"], waktu_setuju))
                run("UPDATE pesanan SET total=? WHERE id=? AND penjahit_id=?", (harga_baru, p_ops["id"], u["id"]))
                notif(p_ops["pelanggan_id"], f"Perubahan harga pesanan {p_ops['jenis']} dicatat setelah persetujuan melalui WhatsApp. Harga sebelumnya {rp(harga_lama)}, tambahan {rp(tambahan_harga)}, harga terbaru {rp(harga_baru)}.")
                catat(f"perubahan harga pesanan {p_ops['id']} disetujui via WhatsApp")
                flash("Perubahan harga berhasil dicatat dan riwayat lama tetap tersimpan.")
                st.rerun()
        histori_harga = q("SELECT * FROM perubahan_harga WHERE pesanan_id=? ORDER BY id DESC", (p_ops["id"],))
        for hrg in histori_harga:
            with st.expander(f"{hrg['dibuat_pada']} · {rp(hrg['harga_lama'])} → {rp(hrg['harga_baru'])}"):
                st.write(f"Alasan: {hrg['alasan']} · Tambahan: {rp(hrg['tambahan'])}")
                st.caption(f"Persetujuan: {hrg['status_persetujuan']} · Metode: {hrg['metode_persetujuan']} · Catatan: {hrg['bukti_persetujuan']}")
        st.divider()
        st.markdown("#### Pencatatan pengambilan atau pengiriman")
        if p_ops["status"] == "Siap diambil" and p_ops["sisa"] <= 0:
            with st.form(f"serah_terima_{p_ops['id']}"):
                metode_serah = st.radio("Pilihan pelanggan", ["Diambil langsung (offline)", "Dikirim (online)"])
                tanggal_serah = st.date_input("Tanggal penyerahan/pengiriman", value=date.today())
                sudah_diterima = st.checkbox("Pelanggan sudah menerima pakaian (waktu penerimaan dicatat saat ini)")
                simpan_serah = st.form_submit_button("Simpan metode penyerahan", type="primary")
            if simpan_serah:
                if sudah_diterima:
                    run("UPDATE pesanan SET metode_serah=?,tanggal_kirim=?,tanggal_diterima=?,status='Diambil',selesai_real=COALESCE(selesai_real,?) WHERE id=?", (metode_serah, str(tanggal_serah), datetime.now().isoformat(timespec="minutes"), str(date.today()), p_ops["id"]))
                else:
                    run("UPDATE pesanan SET metode_serah=?,tanggal_kirim=? WHERE id=?", (metode_serah, str(tanggal_serah), p_ops["id"]))
                notif(p_ops["pelanggan_id"], f"Metode penyerahan pesanan {p_ops['jenis']} dicatat: {metode_serah}.")
                catat(f"catat penyerahan pesanan {p_ops['id']}: {metode_serah}")
                flash("Metode penyerahan berhasil dicatat.")
                st.rerun()
        elif p_ops.get("metode_serah"):
            st.info(f"Metode: {p_ops['metode_serah']} · Tanggal: {p_ops.get('tanggal_kirim') or '-'} · Diterima: {p_ops.get('tanggal_diterima') or 'Belum dikonfirmasi'}")
        else:
            st.info("Pencatatan penyerahan tersedia setelah pesanan selesai dan pembayaran lunas.")
        return

    # ======================================================
    # RIWAYAT PESANAN PENJAHIT - SEMUA STATUS TETAP TERSIMPAN
    # ======================================================
    if m == "Riwayat Pesanan":
        seluruh_riwayat = pesanan_lengkap(
            "p.penjahit_id=?",
            (u["id"],)
        )
        st.markdown("#### Riwayat seluruh pesanan")
        st.caption(
            "Semua pesanan akun ini ditampilkan, termasuk yang masih berjalan, "
            "sudah selesai/diambil, dibatalkan, atau dialihkan. Riwayat tidak dihapus "
            "ketika status berubah."
        )
        if not seluruh_riwayat:
            st.info("Belum ada riwayat pesanan untuk akun penjahit ini.")
            return

        filter_status = st.selectbox(
            "Filter status",
            ["Semua"] + STATUS + BATAL + ["Menunggu konfirmasi", "Menunggu DP"],
            key="filter_riwayat_penjahit"
        )
        tampil_riwayat = [
            x for x in seluruh_riwayat
            if filter_status == "Semua" or x["status"] == filter_status
        ]
        st.caption(f"Menampilkan {len(tampil_riwayat)} dari {len(seluruh_riwayat)} pesanan.")
        for item in tampil_riwayat:
            with st.container(border=True):
                st.markdown(f"**#{item['id']:04d} · {item['pelanggan']}**")
                st.write(item["jenis"])
                st.caption(
                    f"Dibuat: {item.get('dibuat') or '-'} · "
                    f"Target: {item.get('tgl_selesai') or '-'} · "
                    f"Selesai: {item.get('selesai_real') or '-'}"
                )
                st.markdown(f"**Status terakhir:** {item['status']}")
                st.write(
                    f"Total: {rp(item['total'])} · Dibayar: {rp(item['dibayar'])} · "
                    f"Sisa: {rp(max(item['sisa'], 0))}"
                )
                if item.get("catatan") or item.get("foto"):
                    with st.expander("Detail pesanan"):
                        if item.get("catatan"):
                            st.text(item["catatan"])
                        if item.get("foto"):
                            st.image(item["foto"], width=180)
                pembayaran_item = q(
                    "SELECT tgl,tipe,jumlah FROM bayar WHERE pesanan_id=? ORDER BY id",
                    (item["id"],)
                )
                if pembayaran_item:
                    with st.expander("Riwayat pembayaran"):
                        st.table([
                            {"Tanggal": b["tgl"], "Jenis": b["tipe"], "Jumlah": rp(b["jumlah"])}
                            for b in pembayaran_item
                        ])
        return

    # ======================================================
    # 1. RINGKASAN
    # ======================================================
    if m == "Ringkasan":
        aktif = [p for p in ps if p["aktif"]]
        masuk = q("SELECT 1 FROM ukuran WHERE diperiksa=0")

        metrik([
            M("Pesanan aktif", ang(len(aktif)) + f" / {KAPASITAS}", DENIM, "keranjang",
              f"Kapasitas terpakai {len(aktif) * 100 // KAPASITAS}%"),
            M("Ukuran masuk", ang(len(masuk)), TOSCA, "ukur", "Menunggu diperiksa"),
            M("Sisa tagihan", rp(sum(p["sisa"] for p in ps if p["sisa"] > 0 and p["status"] != "Dibatalkan")), KUNING, "uang", "Belum dibayar pelanggan"),
            M("Mendesak (<=3 hari)", ang(sum(p["mendesak"] for p in ps)), MARUN, "jam", "Segera dikerjakan")
        ])

        bar(
            "Kapasitas terpakai",
            len(aktif) * 100 // KAPASITAS,
            MARUN if len(aktif) >= KAPASITAS * .8 else TOSCA
        )

        grafik_pemasukan()
        st.subheader("Pengingat")

        if len(aktif) >= KAPASITAS:
            st.error(f"Kapasitas penuh ({len(aktif)} pesanan aktif). Pertimbangkan menolak atau mengoper pesanan baru.")

        if masuk:
            st.warning(f"{len(masuk)} ukuran dari pelanggan menunggu diperiksa.")

        for p in ps:
            if p["mendesak"]:
                st.error(
                    f"{p['pelanggan']} - {p['jenis']}: "
                    f"{'TERLAMBAT' if p['hari'] < 0 else str(p['hari']) + ' hari lagi'}"
                    + (" | bahan (benang/kancing/dll) belum siap!" if not p["bahan_siap"] else "")
                )
            elif p["proses"] and not p["bahan_siap"]:
                st.warning(
                    f"{p['pelanggan']} - {p['jenis']}: bahan belum siap, "
                    f"tenggat {p['hari']} hari lagi."
                )

            if p["status"] == "Siap diambil" and p["sisa"] > 0:
                st.info(f"{p['pelanggan']} siap diambil, tagihan {rp(p['sisa'])}")

        st.subheader("Antrian pengerjaan")
        st.caption("Urutan: tanggal janji terdekat dulu, lalu yang sudah DP.")

        urut = sorted(
            [p for p in aktif if p["proses"]],
            key=lambda p: (p["tgl_selesai"], p["dibayar"] == 0)
        )

        for i, p in enumerate(urut, 1):
            st.markdown(
                f'<div class="kartu" style="animation-delay:{i * .06}s">'
                f'<b>{i}. {p["pelanggan"]}</b> - {p["jenis"]} · '
                f'janji {p["tgl_selesai"]} · {p["status"]} · '
                f'{"sudah DP" if p["dibayar"] else "belum DP"} · '
                f'{"bahan siap" if p["bahan_siap"] else "bahan belum siap"}'
                f'</div>',
                unsafe_allow_html=True
            )

        if not urut:
            st.caption("Tidak ada pesanan dalam pengerjaan.")

    # ======================================================
    # 2. PAPAN KERJA
    # ======================================================
    elif m == "Papan Kerja":
        st.caption(
            "Klik tombol untuk memindahkan pesanan ke tahap berikutnya. "
            "Pelanggan otomatis mendapat notifikasi, dan saat Siap diambil "
            "Anda bisa langsung menghubunginya lewat WhatsApp."
        )

        kol = st.columns(5)

        for k, s in enumerate(STATUS[:5]):
            isi = sorted(
                [o for o in ps if o["status"] == s],
                key=lambda o: o["tgl_selesai"]
            )

            with kol[k]:
                st.markdown(
                    f'<div class="kol" style="--c:{WARNA_STATUS[k]}">'
                    f'<span>{s}</span><b>{len(isi)}</b></div>',
                    unsafe_allow_html=True
                )

                for o in isi:
                    with st.container(border=True):
                        st.markdown(
                            f"{':red[●]' if o['mendesak'] else ':green[●]'} "
                            f"**{o['pelanggan']}**  \n"
                            f"{o['jenis']}  \n"
                            f"janji {o['tgl_selesai']}"
                            + ("  \n:orange[bahan belum siap]" if not o["bahan_siap"] else "")
                            + (
                                f"  \n:red[sisa {rp(o['sisa'])}]"
                                if o["sisa"] > 0
                                else "  \n:green[lunas]"
                            )
                        )

                        if k < 4:
                            if st.button(
                                STATUS[k + 1],
                                key=f"kb{o['id']}",
                                icon=":material/arrow_forward:"
                            ):
                                ubah_status(o, STATUS[k + 1])
                                st.rerun()
                        else:
                            st.link_button(
                                "Hubungi via WhatsApp",
                                wa(o["pelanggan_hp"], teks_wa_siap(o)),
                                icon=":material/chat:",
                                key=f"kw{o['id']}"
                            )

                if not isi:
                    st.caption("Kosong")

        st.caption(
            "Setelah lunas, tanyakan melalui WhatsApp apakah pelanggan ingin mengambil langsung atau dikirim. "
            "Catat metode penyerahan dan waktu penerimaan melalui menu Biaya & Perubahan."
        )

    # ======================================================
    # 3. DASHBOARD
    # ======================================================
    elif m == "Dashboard":
        sah = [p for p in ps if p["status"] in STATUS]

        telat = sum(p["telat"] for p in sah)

        dur = [
            (date.fromisoformat(p["selesai_real"]) - date.fromisoformat(p["dibuat"])).days
            for p in sah
            if p["selesai_real"] and p["dibuat"]
        ]

        ukr = {}

        for u in q(
            "SELECT pelanggan_id, MAX(tgl) tgl FROM ukuran "
            "WHERE diperiksa IN (0,1) GROUP BY pelanggan_id"
        ):
            ukr[u["pelanggan_id"]] = u["tgl"]

        lama = sum(
            1 for t in ukr.values()
            if (date.today() - date.fromisoformat(t)).days > 365
        )

        pt = telat * 100 // len(sah) if sah else 0

        metrik([
            M("Total pesanan", ang(len(sah)), DENIM, "keranjang", "Semua waktu"),
            M("% terlambat", ang(pt) + "%", MARUN, "jam", f"{telat} dari {len(sah)} pesanan"),
            M("Piutang", rp(sum(p["sisa"] for p in sah if p["sisa"] > 0)), KUNING, "uang", "Belum lunas"),
            M("Rata-rata durasi", f"{sum(dur) / len(dur):.1f} hari" if dur else "-", TOSCA, "jam", "Dari dibuat sampai selesai")
        ])

        bar("Pesanan terlambat", pt, MARUN)

        bar(
            f"Pelanggan perlu ukur ulang (>1 tahun): {lama} dari {len(ukr)}",
            lama * 100 // len(ukr) if ukr else 0,
            KUNING
        )

        bln = {}

        for p in ps:
            bulan = (p["dibuat"] or p["tgl_selesai"])[:7]
            bln[bulan] = bln.get(bulan, 0) + 1

        with st.container(border=True):
            st.markdown(
                '<div class="ctitle">Pesanan per bulan</div>',
                unsafe_allow_html=True
            )

            if bln:
                st.bar_chart(dict(sorted(bln.items())), color=MARUN, height=240)

        grafik_pemasukan()

        ditolak = sum(p["status"] in BATAL[1:] for p in ps)
        st.caption(f"Dioper / ditolak karena penuh: {ditolak} pesanan")

    # ======================================================
    # 4. PELANGGAN & UKURAN
    # ======================================================
    elif m == "Pelanggan & Ukuran":
        cari = st.text_input("Cari nama / HP")

        pel = q(
            "SELECT * FROM users WHERE role='pelanggan' "
            "AND (nama LIKE ? OR hp LIKE ?)",
            (f"%{cari}%", f"%{cari}%")
        )

        # Tambah pelanggan
        with st.expander("Tambah pelanggan"):
            with st.form("tp", clear_on_submit=True):
                n = st.text_input("Nama")
                h = st.text_input("Nomor HP")

                if st.form_submit_button("Simpan"):
                    if not (n.strip() and h.strip().isdigit()):
                        st.error("Nama dan HP (angka) wajib.")

                    elif q("SELECT 1 FROM users WHERE hp=?", (h.strip(),)):
                        st.error("Nomor HP sudah terdaftar.")

                    else:
                        run(
                            "INSERT INTO users(username,nama,hp,pw,role) "
                            "VALUES(?,?,?,?,'pelanggan')",
                            (h.strip(), n.strip(), h.strip(), hp("12345678"))
                        )

                        catat(f"tambah pelanggan {h.strip()}")

                        flash(
                            "Pelanggan tersimpan. Jika ia mendaftar sendiri "
                            "dengan No. HP ini, akunnya otomatis terhubung "
                            "ke data ini."
                        )
                        st.rerun()

        # Tampilan ketika pelanggan tidak ditemukan
        if not pel:
            if cari.strip():
                st.markdown("""
                    <div style="
                        text-align: center;
                        padding: 42px 20px;
                        background: #FAFCF9;
                        border: 1px solid #D8C9A3;
                        border-radius: 12px;
                        margin-top: 15px;
                    ">
                        <div style="
                            font-family: 'Cormorant Garamond', serif;
                            font-size: 32px;
                            font-weight: 600;
                            color: #064E3B;
                        ">
                            No Result Found
                        </div>
                        <div style="
                            width: 55px;
                            height: 2px;
                            background: #C5A45D;
                            margin: 12px auto 16px;
                        "></div>
                        <div style="
                            font-family: 'DM Sans', sans-serif;
                            font-size: 13px;
                            color: #64756B;
                            line-height: 1.7;
                        ">
                            Pelanggan yang kamu cari tidak ditemukan.
                            <br>
                            Periksa kembali nama atau nomor HP.
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            else:
                st.info(
                    "Belum ada data pelanggan. "
                    "Silakan tambahkan pelanggan terlebih dahulu."
                )

            return

        # Pilih pelanggan
        p = st.selectbox(
            "Pelanggan",
            pel,
            format_func=lambda x: f"{x['nama']} ({x['hp']})"
        )

        pp = [o for o in ps if o["pelanggan_id"] == p["id"]]

        metrik([
            M("Total pesanan", ang(len(pp)), DENIM, "keranjang", "Riwayat pelanggan ini"),
            M("Sisa tagihan", rp(sum(o["sisa"] for o in pp if o["sisa"] > 0 and o["status"] in STATUS)), KUNING, "uang", "Belum lunas"),
            M("Jenis ukuran tersimpan", ang(len(terakhir(p["id"]))), TOSCA, "ukur", "Versi terbaru")
        ])

        # Riwayat pesanan
        with st.expander(f"Riwayat pesanan ({len(pp)})", expanded=bool(pp)):
            for o in sorted(pp, key=lambda o: o["tgl_selesai"], reverse=True):
                st.markdown(
                    f'<div class="kartu"><b>#{o["id"]:04d} {o["jenis"]}</b> · '
                    f'janji {o["tgl_selesai"]} · {o["status"]} · '
                    f'total {rp(o["total"])} · '
                    f'{"LUNAS" if o["sisa"] <= 0 else "sisa " + rp(o["sisa"])}</div>',
                    unsafe_allow_html=True
                )

            if not pp:
                st.caption("Belum ada pesanan.")

        # Riwayat ukuran
        st.markdown("#### Riwayat ukuran (tiap perubahan = versi baru bertanggal)")

        for u in q(
            "SELECT * FROM ukuran WHERE pelanggan_id=? ORDER BY id DESC",
            (p["id"],)
        ):
            d = json.loads(u["data"])
            badge, hari = umur_ukuran(u["tgl"])

            tag = {
                1: "diperiksa",
                0: "diisi pelanggan, belum diperiksa",
                2: "digantikan versi baru"
            }[u["diperiksa"]]

            with st.expander(
                f"{u['jenis']} - {u['tgl']} - {tag}"
                + (f" - {badge} ({hari} hari)" if u["diperiksa"] == 1 else "")
            ):
                if u["diperiksa"] != 0:
                    st.table({k: [f"{v} cm"] for k, v in d.items()})

                else:
                    with st.form(f"cek{u['id']}"):
                        cols = st.columns(3)

                        baru = {
                            k: cols[i % 3].number_input(
                                k, 0.0, 300.0, float(v), 0.5
                            )
                            for i, (k, v) in enumerate(d.items())
                        }

                        if st.form_submit_button("Perbaiki & setujui"):
                            run(
                                "UPDATE ukuran SET diperiksa=2 WHERE id=?",
                                (u["id"],)
                            )

                            run(
                                "INSERT INTO ukuran(pelanggan_id,jenis,data,diisi_oleh,diperiksa,tgl) "
                                "VALUES(?,?,?,?,1,?)",
                                (
                                    p["id"],
                                    u["jenis"],
                                    json.dumps(baru),
                                    "penjahit",
                                    str(date.today())
                                )
                            )

                            catat(f"setujui ukuran {u['id']}")

                            notif(
                                p["id"],
                                f"Ukuran {u['jenis']} Anda sudah diperiksa penjahit"
                                + (" dan dikoreksi." if baru != d else " dan disetujui.")
                            )

                            flash(
                                f"Ukuran {u['jenis']} {p['nama']} disetujui, "
                                "pelanggan diberi tahu."
                            )
                            st.rerun()

        # Catat ukuran baru
        st.markdown("#### Catat ukuran baru")

        r = form_ukuran("ukuran_p", terakhir(p["id"]))

        if r:
            run(
                "INSERT INTO ukuran(pelanggan_id,jenis,data,diisi_oleh,diperiksa,tgl) "
                "VALUES(?,?,?,?,1,?)",
                (
                    p["id"],
                    r[0],
                    json.dumps(r[1]),
                    "penjahit",
                    str(date.today())
                )
            )

            flash("Ukuran tersimpan sebagai versi baru bertanggal.")
            st.rerun()

    
    # ======================================================
    # 5. PESANAN
    # ======================================================
    
    elif m == "Pesanan":

        pel = q(
            "SELECT * FROM users WHERE role='pelanggan' AND aktif=1"
        )

        kapasitas_penuh = sum(
            p["aktif"] for p in ps
        ) >= KAPASITAS

        if kapasitas_penuh:
            st.error(
                "Kapasitas penuh. Pesanan baru belum dapat diterima."
            )

        st.markdown("### Buat Pesanan Baru")

        
        # --------------------------------------------------
        # PILIHAN LAYANAN
        # --------------------------------------------------
        layanan = st.selectbox(
            "Jenis layanan",
            [
                "Jahit pakaian baru",
                "Permak pakaian",
                "Perbaikan pakaian"
            ],
            key="pesanan_layanan"
        )

        daftar_pakaian = [
            "Kemeja",
            "Blouse",
            "Baju koko",
            "Tunik",
            "Celana panjang",
            "Celana pendek",
            "Rok",
            "Gamis",
            "Dress",
            "Kebaya",
            "Blazer",
            "Jas",
            "Jaket",
            "Outer",
            "Seragam"
        ]

        jenis_pakaian = st.selectbox(
            "Jenis pakaian",
            daftar_pakaian,
            key="pesanan_jenis_pakaian"
        )

        jenis_seragam = None
        jenis_bawahan_seragam = None

        if jenis_pakaian == "Seragam":
            jenis_seragam = st.selectbox(
                "Bagian seragam",
                ["Atasan", "Bawahan", "Keduanya"],
                key="pesanan_bagian_seragam"
            )
            if jenis_seragam in ("Bawahan", "Keduanya"):
                jenis_bawahan_seragam = st.selectbox(
                    "Jenis bawahan seragam",
                    JENIS_BAWAHAN_SERAGAM,
                    key="pesanan_jenis_bawahan_seragam"
                )


        # --------------------------------------------------
        # PILIHAN DETAIL PEKERJAAN
        # --------------------------------------------------
        detail_pekerjaan = None
        panjang_hemming = 0.0

        if layanan == "Permak pakaian":
            kategori_permak = st.selectbox(
                "Kategori Permak",
                [
                    "Potong & Lipat (Hemming)",
                    "Mengecilkan & Membesarkan",
                    "Penyesuaian Pakaian",
                    "Permak Lainnya"
                ],
                key="kategori_permak"
            )

            if kategori_permak == "Potong & Lipat (Hemming)":
                bagian_permak = st.selectbox(
                    "Bagian yang dipotong",
                    ["Celana", "Rok", "Lengan", "Panjang pakaian lainnya"],
                    key="bagian_hemming"
                )
                panjang_hemming = st.number_input(
                    "Panjang hasil yang diinginkan (cm)",
                    min_value=0.0,
                    max_value=300.0,
                    step=0.5,
                    key="panjang_hemming"
                )
                detail_pekerjaan = (
                    f"Potong & Lipat (Hemming) - {bagian_permak}; "
                    f"panjang hasil: {panjang_hemming:g} cm"
                )

            elif kategori_permak == "Mengecilkan & Membesarkan":
                jenis_penyesuaian = st.selectbox(
                    "Jenis penyesuaian",
                    ["Mengecilkan", "Membesarkan"],
                    key="jenis_penyesuaian"
                )
                bagian_permak = st.selectbox(
                    "Bagian yang disesuaikan",
                    ["Pinggang", "Pinggul", "Paha", "Lengan", "Badan", "Bahu", "Lainnya"],
                    key="bagian_penyesuaian"
                )
                if bagian_permak == "Lainnya":
                    bagian_permak_detail = st.text_input(
                        "Sebutkan bagian pakaian",
                        key="bagian_penyesuaian_detail"
                    )
                    bagian_terpilih = bagian_permak_detail or "Belum diisi"
                else:
                    bagian_terpilih = bagian_permak

                ukuran_hasil = st.text_input(
                    "Ukuran hasil yang diinginkan (opsional)",
                    placeholder="Contoh: lingkar pinggang 70 cm",
                    key="ukuran_hasil"
                )
                detail_pekerjaan = (
                    f"{jenis_penyesuaian} - {bagian_terpilih}; "
                    f"ukuran hasil: {ukuran_hasil or 'tidak disebutkan'}"
                )

            elif kategori_permak == "Penyesuaian Pakaian":
                bagian_permak = st.selectbox(
                    "Bagian yang disesuaikan",
                    ["Pinggang", "Lengan", "Bahu", "Badan", "Lainnya"],
                    key="bagian_penyesuaian_lain"
                )
                if bagian_permak == "Lainnya":
                    bagian_permak_detail = st.text_input(
                        "Sebutkan bagian pakaian",
                        key="bagian_penyesuaian_lain_detail"
                    )
                    bagian_terpilih = bagian_permak_detail or "Belum diisi"
                else:
                    bagian_terpilih = bagian_permak
                keterangan_penyesuaian = st.text_area(
                    "Keterangan tambahan (opsional)",
                    key="keterangan_penyesuaian"
                )
                detail_pekerjaan = (
                    f"Penyesuaian Pakaian - {bagian_terpilih}; "
                    f"keterangan: {keterangan_penyesuaian or '-'}"
                )

            else:
                keterangan_permak = st.text_area(
                    "Jelaskan pekerjaan permak",
                    key="detail_permak_lain"
                )
                detail_pekerjaan = f"Permak Lainnya - {keterangan_permak}"

        elif layanan == "Perbaikan pakaian":
            kategori_perbaikan = st.selectbox(
                "Kategori Perbaikan",
                [
                    "Ganti Komponen Rusak",
                    "Tambal & Jahit Sobek",
                    "Pasang Atribut",
                    "Perbaikan Lainnya"
                ],
                key="kategori_perbaikan"
            )

            if kategori_perbaikan == "Ganti Komponen Rusak":
                jenis_komponen = st.selectbox(
                    "Komponen yang diganti",
                    ["Resleting", "Kancing", "Karet pinggang", "Lainnya"],
                    key="jenis_komponen"
                )
                if jenis_komponen == "Lainnya":
                    jenis_komponen_detail = st.text_input(
                        "Sebutkan komponen yang diganti",
                        key="detail_komponen"
                    )
                    komponen_terpilih = jenis_komponen_detail or "Belum diisi"
                else:
                    komponen_terpilih = jenis_komponen

                lokasi_perbaikan = st.text_input(
                    "Lokasi komponen",
                    placeholder="Contoh: bagian depan celana",
                    key="lokasi_komponen"
                )
                jumlah_komponen = st.number_input(
                    "Jumlah komponen",
                    min_value=1,
                    step=1,
                    key="jumlah_komponen"
                )
                detail_pekerjaan = (
                    f"Ganti Komponen - {komponen_terpilih}; "
                    f"lokasi: {lokasi_perbaikan or 'belum diisi'}; "
                    f"jumlah: {jumlah_komponen}"
                )

            elif kategori_perbaikan == "Tambal & Jahit Sobek":
                jenis_kerusakan = st.selectbox(
                    "Jenis kerusakan",
                    ["Pakaian sobek", "Kain berlubang", "Jahitan lepas", "Lainnya"],
                    key="jenis_kerusakan"
                )
                if jenis_kerusakan == "Lainnya":
                    jenis_kerusakan_detail = st.text_input(
                        "Jelaskan jenis kerusakan",
                        key="detail_kerusakan"
                    )
                    kerusakan_terpilih = jenis_kerusakan_detail or "Belum diisi"
                else:
                    kerusakan_terpilih = jenis_kerusakan

                lokasi_perbaikan = st.text_input(
                    "Lokasi kerusakan",
                    placeholder="Contoh: bagian lutut celana",
                    key="lokasi_kerusakan"
                )
                detail_pekerjaan = (
                    f"Tambal & Jahit Sobek - {kerusakan_terpilih}; "
                    f"lokasi: {lokasi_perbaikan or 'belum diisi'}"
                )

            elif kategori_perbaikan == "Pasang Atribut":
                jenis_atribut = st.selectbox(
                    "Jenis atribut",
                    ["Badge", "Logo", "Nama", "Pangkat", "Lainnya"],
                    key="jenis_atribut"
                )
                if jenis_atribut == "Lainnya":
                    jenis_atribut_detail = st.text_input(
                        "Sebutkan jenis atribut",
                        key="detail_jenis_atribut"
                    )
                    atribut_terpilih = jenis_atribut_detail or "Belum diisi"
                else:
                    atribut_terpilih = jenis_atribut

                lokasi_atribut = st.text_input(
                    "Lokasi pemasangan",
                    placeholder="Contoh: lengan kanan",
                    key="lokasi_atribut"
                )
                jumlah_atribut = st.number_input(
                    "Jumlah atribut",
                    min_value=1,
                    step=1,
                    key="jumlah_atribut"
                )
                keterangan_atribut = st.text_area(
                    "Keterangan tambahan (opsional)",
                    key="keterangan_atribut",
                    placeholder="Contoh: logo organisasi berbahan bordir"
                )
                detail_pekerjaan = (
                    f"Pasang Atribut - {atribut_terpilih}; "
                    f"lokasi: {lokasi_atribut or 'belum diisi'}; "
                    f"jumlah: {jumlah_atribut}; "
                    f"keterangan: {keterangan_atribut or '-'}"
                )

            else:
                keterangan_perbaikan = st.text_area(
                    "Jelaskan perbaikan yang dibutuhkan",
                    key="detail_perbaikan_lain"
                )
                detail_pekerjaan = f"Perbaikan Lainnya - {keterangan_perbaikan}"

        # --------------------------------------------------
        # DAFTAR UKURAN DINAMIS SESUAI JENIS PAKAIAN
        # --------------------------------------------------
        if jenis_pakaian == "Seragam":
            jenis_versi_pesanan, daftar_ukuran = daftar_ukuran_pakaian(
                jenis_pakaian, jenis_seragam, jenis_bawahan_seragam
            )
        else:
            jenis_versi_pesanan, daftar_ukuran = daftar_ukuran_pakaian(jenis_pakaian)

        foto = st.file_uploader(
            "Foto referensi (opsional)",
            type=["png", "jpg", "jpeg"],
            key="pesanan_foto_referensi"
        )

        # --------------------------------------------------
        # PILIH PELANGGAN TERLEBIH DAHULU AGAR UKURAN TERSIMPAN
        # BISA LANGSUNG DIPANGGIL KEMBALI DI FORM PESANAN.
        # --------------------------------------------------
        p = st.selectbox(
            "Pelanggan",
            pel,
            index=None,
            format_func=lambda x: f"{x['nama']} ({x['hp']})",
            key="pesanan_pelanggan_baru"
        )
        ukuran_pelanggan = terakhir(p["id"]) if p else {}
        ukuran_tersimpan = ukuran_pelanggan.get(jenis_versi_pesanan, {})

        if layanan == "Jahit pakaian baru" and daftar_ukuran:
            if ukuran_tersimpan:
                st.success(
                    f"Ukuran {jenis_versi_pesanan} milik {p['nama']} ditemukan. "
                    "Angka otomatis diisikan dari data Ukuran Saya dan masih bisa diedit."
                    if p else "Pilih pelanggan untuk memuat ukuran yang pernah disimpan."
                )
            elif p:
                st.info(
                    "Belum ada ukuran tersimpan untuk jenis pakaian ini. "
                    "Isi ukuran di bawah; setelah pesanan berhasil dibuat, ukuran akan otomatis tersimpan."
                )
            else:
                st.info("Pilih pelanggan terlebih dahulu agar ukuran tersimpan bisa dimuat otomatis.")

        # --------------------------------------------------
        # FORM DATA DAN PENYIMPANAN PESANAN
        # --------------------------------------------------
        with st.form("buat_pesanan_form"):
            st.markdown("#### Detail Ukuran dan Pekerjaan")
            detail_ukuran = []
            detail_ukuran_data = {}

            if layanan == "Jahit pakaian baru" and daftar_ukuran:
                st.caption("Ukuran dalam cm. Data yang sudah tersimpan akan otomatis terisi.")
                for nama_ukuran in daftar_ukuran:
                    nilai = st.number_input(
                        f"{nama_ukuran} (cm)",
                        min_value=0.0,
                        max_value=300.0,
                        value=float(ukuran_tersimpan.get(nama_ukuran, 0.0)),
                        step=0.5,
                        key=_ukuran_widget_key(
                            f"pesanan_{p['id'] if p else 'belum_pilih'}",
                            jenis_versi_pesanan,
                            nama_ukuran
                        )
                    )
                    if nilai > 0:
                        detail_ukuran_data[nama_ukuran] = float(nilai)
                    detail_ukuran.append(f"{nama_ukuran}: {nilai:g} cm")
            elif detail_pekerjaan:
                st.info(f"Detail pekerjaan: {detail_pekerjaan}")

            st.markdown("#### Data Pesanan")
            tgl = st.date_input(
                "Tanggal selesai yang dijanjikan",
                value=date.today() + timedelta(days=7),
                min_value=date.today(),
                key="pesanan_tanggal_selesai"
            )
            tot = st.number_input(
                "Total harga jasa/pesanan (Rp) — dasar perhitungan fee admin", min_value=0, step=10000,
                key="pesanan_total_harga"
            )
            dp = st.number_input(
                "Uang muka / DP (Rp)", min_value=0, step=10000,
                key="pesanan_dp"
            )
            bahan = st.checkbox(
                "Bahan sudah tersedia", value=True,
                key="pesanan_bahan_siap"
            )
            st.markdown("#### Informasi Tambahan")
            cat = st.text_area(
                "Catatan model / kain / permintaan pelanggan",
                key="pesanan_catatan_tambahan"
            )
            simpan = st.form_submit_button(
                "Buat Pesanan", type="primary", use_container_width=True
            )

        # --------------------------------------------------
        # SIMPAN PESANAN
        # --------------------------------------------------
        if simpan:
            if kapasitas_penuh:
                st.error("Kapasitas penuh. Pesanan tidak dapat disimpan.")
            elif not p:
                st.error("Pilih pelanggan terlebih dahulu.")
            elif tot <= 0:
                st.error("Total harga harus lebih dari Rp0.")
            elif dp <= 0:
                st.error("DP wajib diisi lebih dari Rp0 sebelum pesanan diterima.")
            elif dp > tot:
                st.error("DP tidak boleh melebihi total.")
            elif layanan == "Permak pakaian" and kategori_permak == "Potong & Lipat (Hemming)" and panjang_hemming <= 0:
                st.error("Masukkan panjang hasil pakaian yang diinginkan.")
            else:
                jenis_pesanan = f"{layanan} - {jenis_pakaian}"
                if jenis_pakaian == "Seragam":
                    jenis_pesanan += f" ({jenis_seragam}"
                    if jenis_bawahan_seragam:
                        jenis_pesanan += f" - {jenis_bawahan_seragam}"
                    jenis_pesanan += ")"
                if detail_pekerjaan:
                    jenis_pesanan += f" - {detail_pekerjaan}"

                catatan_lengkap = (
                    f"Layanan: {layanan}\n"
                    f"Jenis pakaian: {jenis_pakaian}\n"
                )
                if jenis_pakaian == "Seragam":
                    catatan_lengkap += (
                        f"Bagian seragam: {jenis_seragam}\n"
                        + (f"Jenis bawahan: {jenis_bawahan_seragam}\n" if jenis_bawahan_seragam else "")
                    )
                if detail_pekerjaan:
                    catatan_lengkap += f"Jenis pekerjaan: {detail_pekerjaan}\n"
                catatan_lengkap += (
                    f"Jenis pakaian / ukuran acuan: {jenis_versi_pesanan}\n"
                    "\nDETAIL UKURAN:\n"
                    + ("\n".join(detail_ukuran) if detail_ukuran else "Tidak ada ukuran tambahan.")
                    + "\n\nCATATAN TAMBAHAN:\n"
                    + cat
                )

                oid = run(
                    "INSERT INTO pesanan("
                    "pelanggan_id,jenis,catatan,tgl_selesai,"
                    "status,total,bahan_siap,dibuat,foto,penjahit_id,dp_wajib"
                    ") VALUES(?,?,?,?,'Baru',?,?,?,?,?,?)",
                    (
                        p["id"], jenis_pesanan, catatan_lengkap, str(tgl),
                        tot, int(bahan), str(date.today()),
                        foto.getvalue() if foto else None, u["id"], int(dp)
                    )
                )

                # Simpan ukuran dari form pesanan ke Riwayat Ukuran pelanggan.
                # Jika angkanya sama dengan versi terakhir, tidak membuat duplikasi.
                if layanan == "Jahit pakaian baru" and detail_ukuran_data:
                    data_lama = ukuran_tersimpan or {}
                    data_baru = detail_ukuran_data
                    if data_baru != data_lama:
                        run(
                            "INSERT INTO ukuran(pelanggan_id,jenis,data,diisi_oleh,diperiksa,tgl) "
                            "VALUES(?,?,?,?,1,?)",
                            (
                                p["id"], jenis_versi_pesanan,
                                json.dumps(data_baru), "pesanan", str(date.today())
                            )
                        )

                if dp > 0:
                    run(
                        "INSERT INTO bayar(pesanan_id,jumlah,tipe,tgl) "
                        "VALUES(?,?,'DP',?)",
                        (oid, dp, str(date.today()))
                    )

                catat("buat pesanan")
                notif(
                    p["id"],
                    f"Pesanan {jenis_pesanan} Anda diterima. "
                    f"Janji selesai {tgl}. Total {rp(tot)}, DP {rp(dp)}, "
                    f"sisa {rp(tot - dp)}."
                )
                flash(
                    f"Pesanan #{oid:04d} {p['nama']} - {jenis_pesanan} diterima. "
                    f"Total {rp(tot)}, DP {rp(dp)}, sisa {rp(tot - dp)}."
                )
                if 0 < dp < tot * .5:
                    flash("DP kurang dari 50% dari total (disarankan 50%).", "warning")
                st.rerun()

        # --------------------------------------------------
        # DAFTAR PESANAN
        # --------------------------------------------------
        for o in ps:

            c = st.columns([4, 2, 2, 2])

            c[0].write(
                f"{':red[●]' if o['mendesak'] else ':green[●]'} "
                f"**{o['pelanggan']}** - {o['jenis']} "
                f"(janji {o['tgl_selesai']})"
                + ("  :orange[DP < 50%]" if o["dp_kecil"] else "")
            )

            if o["status"] in STATUS:

                s = c[1].selectbox(
                    "Status",
                    STATUS,
                    STATUS.index(o["status"]),
                    key=f"s{o['id']}",
                    label_visibility="collapsed"
                )

                if s != o["status"]:
                    ubah_status(o, s)
                    st.rerun()

                b = c[2].checkbox(
                    "Bahan siap",
                    bool(o["bahan_siap"]),
                    key=f"b{o['id']}"
                )

                if b != bool(o["bahan_siap"]):
                    run(
                        "UPDATE pesanan SET bahan_siap=? WHERE id=?",
                        (int(b), o["id"])
                    )
                    st.rerun()

                if o["aktif"]:

                    with c[3].popover("Batalkan"):

                        al = st.selectbox(
                            "Alasan",
                            BATAL,
                            key=f"al{o['id']}"
                        )

                        if st.button("Simpan", key=f"bt{o['id']}"):

                            run(
                                "UPDATE pesanan SET status=? WHERE id=?",
                                (al, o["id"])
                            )

                            catat(f"{al} pesanan {o['id']}")

                            notif(
                                o["pelanggan_id"],
                                f"Pesanan {o['jenis']} Anda: {al}."
                            )

                            flash(
                                f"Pesanan {o['pelanggan']} - "
                                f"{o['jenis']}: {al}.",
                                "warning"
                            )

                            st.rerun()

            else:
                c[1].write(f"{o['status']}")

            if o["catatan"] or o["foto"]:

                with st.expander("Detail model dan ukuran"):

                    if o["catatan"]:
                        st.text(o["catatan"])

                    if o["foto"]:
                        st.image(o["foto"], width=160)

    # ======================================================
    # 6. PEMBAYARAN & NOTA
    # ======================================================
    elif m == "Pembayaran & Nota":
        if not ps:
            st.info("Belum ada pesanan.")
            return

        opsi = sorted(
            [x for x in ps if x["total"] > 0],
            key=lambda x: (
                x["status"] != "Siap diambil",
                x["sisa"] <= 0,
                x["tgl_selesai"]
            )
        )
        if not opsi:
            st.info("Belum ada pesanan yang sudah dikonfirmasi harga dan DP-nya.")
            return

        p = st.selectbox(
            "Pesanan",
            opsi,
            index=next(
                (
                    i for i, x in enumerate(opsi)
                    if x["id"] == st.session_state.get("_pilih_bayar")
                ),
                0
            ),
            format_func=lambda x:
                f"#{x['id']} {x['pelanggan']} - {x['jenis']} "
                f"({x['status']}, "
                + ("lunas" if x["sisa"] <= 0 else f"sisa {rp(x['sisa'])}")
                + ")"
        )

        metrik([
            M("Total", rp(p["total"]), DENIM, "uang", p["status"]),
            M("Sudah dibayar", rp(p["dibayar"]), TOSCA, "uang", "DP + cicilan"),
            M(
                "Sisa tagihan",
                rp(max(p["sisa"], 0)),
                MARUN if p["sisa"] > 0 else TOSCA,
                "file",
                "LUNAS" if p["sisa"] <= 0 else "Belum lunas"
            )
        ])

        if p["status"] == "Menunggu DP":
            st.info(
                f"Pesanan belum masuk antrean. DP wajib {rp(p['dp_wajib'])}; "
                f"baru tercatat {rp(p['dibayar'])}. Konfirmasi pembayaran setelah uang diterima."
            )

        if p["sisa"] <= 0:
            st.success("Pesanan ini sudah lunas. Nota akhir ada di bawah.")

        else:
            siap = p["status"] == "Siap diambil"
            menunggu_dp = p["status"] == "Menunggu DP"

            if siap:
                st.info("Pesanan siap diambil: catat pelunasan untuk menyerahkan pakaian.")

            with st.form(f"by{p['id']}"):
                c = st.columns(2)
                pilihan_tipe = ["DP", "Simulasi DP"] if menunggu_dp else ["DP", "Cicilan", "Pelunasan", "Simulasi Pelunasan"]
                t = c[1].selectbox(
                    "Tipe pembayaran",
                    pilihan_tipe,
                    index=0 if menunggu_dp else (2 if siap else (1 if p["dibayar"] else 0))
                )
                j = c[0].number_input(
                    "Jumlah yang diterima (Rp)",
                    min_value=0, step=10000,
                    value=int(max(p["dp_wajib"] - p["dibayar"], 0)) if menunggu_dp else (int(p["sisa"]) if siap else 0)
                )
                if st.form_submit_button(
                    "Konfirmasi DP diterima" if menunggu_dp else (
                        "Catat pelunasan & serahkan pakaian" if siap else "Catat pembayaran"
                    ),
                    type="primary"
                ):
                    if j <= 0 or j > p["sisa"]:
                        st.error(f"Jumlah harus 1 sampai {rp(p['sisa'])}.")
                    elif t == "Pelunasan" and j != p["sisa"]:
                        st.error(f"Pelunasan harus sama dengan sisa tagihan ({rp(p['sisa'])}).")
                    else:
                        catat_bayar(p, j, t)
                        st.rerun()

        nota(pesanan_lengkap("p.id=?", (p["id"],))[0], "p")

    # ======================================================
    # 7. BELUM LUNAS
    # ======================================================
    elif m == "Belum Lunas":
        bl = [
            p for p in ps
            if p["sisa"] > 0 and (p["status"] in STATUS or p["status"] == "Menunggu DP")
        ]

        metrik([
            M("Total tagihan", rp(sum(p["sisa"] for p in bl)), MARUN, "uang", "Belum lunas"),
            M("Pesanan belum lunas", ang(len(bl)), DENIM, "keranjang", "Perlu ditagih")
        ])

        for p in bl:
            c = st.columns([5, 2])

            c[0].write(
                f"**{p['pelanggan']}** - {p['jenis']}: "
                f"{rp(p['sisa'])} (status {p['status']})"
            )

            c[1].link_button(
                "Tagih via WA",
                wa(
                    p["pelanggan_hp"],
                    teks_wa_siap(p)
                    if p["status"] == "Siap diambil"
                    else (
                        f"Halo {p['pelanggan']}, pesanan {p['jenis']} "
                        f"Anda sisa pembayaran {rp(p['sisa'])}. "
                        "Terima kasih  - Jahitin ID"
                    )
                ),
                key=f"wa{p['id']}"
            )

        if not bl:
            st.success("Semua pesanan lunas")

    # ======================================================
    # 8. LAPOR KE ADMIN
    # ======================================================
    else:
        st.write(
            "Ajukan reset password / nonaktifkan akun pelanggan, "
            "atau laporkan kendala. Admin hanya mengelola akun & sistem, "
            "bukan data usaha."
        )

        me = st.session_state.user
        jn = st.selectbox("Jenis laporan", JENIS_LAPOR)

        pel = (
            q("SELECT id,nama,hp FROM users WHERE role='pelanggan' ORDER BY nama")
            if jn in JENIS_AKUN else []
        )

        if jn in JENIS_AKUN and not pel:
            st.info("Belum ada akun pelanggan.")

        with st.form("lap", clear_on_submit=True):
            tg = (
                st.selectbox(
                    "Akun pelanggan yang dimaksud",
                    pel,
                    format_func=lambda x: f"{x['nama']} ({x['hp']})"
                )
                if pel else None
            )

            t = st.text_area("Pesan / keterangan")

            if st.form_submit_button("Kirim laporan", type="primary") and t.strip():
                run(
                    "INSERT INTO laporan(dari,jenis,pesan,tgl,target,status) "
                    "VALUES(?,?,?,?,?,'Baru')",
                    (
                        me["username"],
                        jn,
                        t.strip(),
                        str(date.today()),
                        tg["id"] if tg else None
                    )
                )

                notif_role("admin", f"Laporan baru dari {me['nama']}: {jn}.")
                catat("lapor admin")

                flash(
                    "Laporan terkirim ke Admin. Balasannya akan muncul "
                    "di bawah dan di notifikasi."
                )
                st.rerun()

        st.markdown("#### Laporan saya")

        for l in q(
            "SELECT l.*, u.nama t_nama FROM laporan l "
            "LEFT JOIN users u ON u.id=l.target "
            "WHERE l.dari=? ORDER BY l.id DESC",
            (me["username"],)
        ):
            with st.expander(
                f"{':green[●]' if l['balasan'] else ':orange[●]'} "
                f"#{l['id']} {l['jenis'] or 'Umum'}"
                + (f" - {l['t_nama']}" if l["t_nama"] else "")
                + f" ({l['tgl']})"
            ):
                st.write(l["pesan"])

                if l["balasan"]:
                    st.success(
                        f"Balasan Admin ({l['tgl_balas']}): {l['balasan']}"
                    )
                else:
                    st.caption("Menunggu balasan Admin.")

        st.link_button("Hubungi Admin via WhatsApp", WA_ADMIN)


# ---------- Form pemesanan pelanggan ----------
def form_pesanan_pelanggan():
    u = st.session_state.user
    penjahit_list = q(
        "SELECT id, nama, username FROM users WHERE role='penjahit' AND aktif=1 ORDER BY nama"
    )
    if not penjahit_list:
        st.warning("Belum ada penjahit aktif. Silakan hubungi Admin.")
        return

    beban = {}
    for pj in penjahit_list:
        hasil = q(
            """SELECT COUNT(*) n FROM pesanan
               WHERE penjahit_id=?
                 AND status NOT IN ('Diambil','Dibatalkan','Dioper ke teman','Ditolak (penuh)')""",
            (pj["id"],)
        )
        beban[pj["id"]] = hasil[0]["n"] if hasil else 0

    st.markdown("#### Pilih penjahit")
    st.caption(
        "Daftar ini diambil langsung dari database. Setiap penjahit yang ditambahkan "
        "Admin dan berstatus aktif otomatis muncul di sini tanpa mengubah kode aplikasi."
    )
    for pj in penjahit_list:
        tersedia = beban[pj["id"]] < KAPASITAS
        with st.container(border=True):
            c = st.columns([3, 2])
            c[0].markdown(f"**{pj['nama']}**")
            c[0].caption("Penjahit Jahitin ID")
            c[1].markdown(":green[● Tersedia]" if tersedia else ":orange[● Kapasitas penuh]")
            c[1].caption(f"{beban[pj['id']]} pesanan aktif")

    pilihan_tersedia = [pj for pj in penjahit_list if beban[pj["id"]] < KAPASITAS]
    if not pilihan_tersedia:
        st.error("Semua penjahit sedang penuh. Coba lagi nanti.")
        return

    # Pilihan layanan diletakkan di luar form agar rincian menyesuaikan pilihan pengguna.
    st.markdown("#### Detail pesanan")
    layanan = st.selectbox(
        "Jenis layanan",
        ["Jahit pakaian baru", "Permak pakaian", "Perbaikan pakaian"],
        key="pel_layanan"
    )
    pakaian = st.selectbox(
        "Jenis pakaian",
        ["Kemeja", "Blouse", "Baju koko", "Tunik", "Celana panjang",
         "Celana pendek", "Rok", "Gamis", "Dress", "Kebaya", "Blazer",
         "Jas", "Jaket", "Outer", "Seragam"],
        key="pel_jenis_pakaian"
    )

    detail_pekerjaan = ""
    if layanan == "Jahit pakaian baru":
        detail_pekerjaan = st.text_area(
            "Model atau detail pakaian",
            placeholder="Contoh: kemeja lengan panjang, kerah shanghai, kancing depan.",
            key="pel_detail_jahit"
        )
    elif layanan == "Permak pakaian":
        kategori = st.selectbox(
            "Kategori permak",
            ["Potong & Lipat (Hemming)", "Mengecilkan & Membesarkan",
             "Penyesuaian Pakaian", "Permak Lainnya"],
            key="pel_kategori_permak"
        )
        if kategori == "Potong & Lipat (Hemming)":
            bagian = st.selectbox("Bagian yang dipotong", ["Celana", "Rok", "Lengan", "Panjang pakaian lainnya"], key="pel_hemming_bagian")
            panjang = st.number_input("Panjang hasil yang diinginkan (cm)", min_value=0.0, max_value=300.0, step=0.5, key="pel_hemming_panjang")
            detail_pekerjaan = f"{kategori} - {bagian}; panjang hasil: {panjang:g} cm"
        elif kategori == "Mengecilkan & Membesarkan":
            arah = st.selectbox("Jenis penyesuaian", ["Mengecilkan", "Membesarkan"], key="pel_resize_arah")
            bagian = st.selectbox("Bagian yang disesuaikan", ["Pinggang", "Pinggul", "Paha", "Lengan", "Badan", "Bahu", "Lainnya"], key="pel_resize_bagian")
            ukuran_hasil = st.text_input("Ukuran hasil yang diinginkan (opsional)", key="pel_resize_ukuran")
            detail_pekerjaan = f"{arah} - {bagian}; ukuran hasil: {ukuran_hasil or 'tidak disebutkan'}"
        elif kategori == "Penyesuaian Pakaian":
            bagian = st.selectbox("Bagian yang disesuaikan", ["Pinggang", "Lengan", "Bahu", "Badan", "Lainnya"], key="pel_adjust_bagian")
            keterangan = st.text_area("Keterangan tambahan (opsional)", key="pel_adjust_keterangan")
            detail_pekerjaan = f"{kategori} - {bagian}; {keterangan}"
        else:
            detail_pekerjaan = st.text_area("Jelaskan pekerjaan permak", key="pel_permak_lain")
    else:
        kategori = st.selectbox(
            "Kategori perbaikan",
            ["Ganti Komponen Rusak", "Tambal & Jahit Sobek", "Pasang Atribut", "Perbaikan Lainnya"],
            key="pel_kategori_perbaikan"
        )
        if kategori == "Ganti Komponen Rusak":
            komponen = st.selectbox("Komponen yang diganti", ["Resleting", "Kancing", "Karet pinggang", "Lainnya"], key="pel_komponen")
            lokasi = st.text_input("Lokasi komponen", placeholder="Contoh: bagian depan celana", key="pel_lokasi_komponen")
            jumlah = st.number_input("Jumlah komponen", min_value=1, step=1, key="pel_jumlah_komponen")
            detail_pekerjaan = f"{kategori} - {komponen}; lokasi: {lokasi}; jumlah: {jumlah}"
        elif kategori == "Tambal & Jahit Sobek":
            kerusakan = st.selectbox("Jenis kerusakan", ["Pakaian sobek", "Kain berlubang", "Jahitan lepas", "Lainnya"], key="pel_jenis_kerusakan")
            lokasi = st.text_input("Lokasi kerusakan", placeholder="Contoh: bagian lutut celana", key="pel_lokasi_kerusakan")
            detail_pekerjaan = f"{kategori} - {kerusakan}; lokasi: {lokasi}"
        elif kategori == "Pasang Atribut":
            atribut = st.selectbox("Jenis atribut", ["Badge", "Logo", "Nama", "Pangkat", "Lainnya"], key="pel_jenis_atribut")
            lokasi = st.text_input("Lokasi pemasangan", placeholder="Contoh: lengan kanan", key="pel_lokasi_atribut")
            jumlah = st.number_input("Jumlah atribut", min_value=1, step=1, key="pel_jumlah_atribut")
            keterangan = st.text_area("Keterangan tambahan (opsional)", key="pel_keterangan_atribut")
            detail_pekerjaan = f"{kategori} - {atribut}; lokasi: {lokasi}; jumlah: {jumlah}; {keterangan}"
        else:
            detail_pekerjaan = st.text_area("Jelaskan perbaikan yang dibutuhkan", key="pel_perbaikan_lain")

    # Ukuran dibuat terstruktur seperti menu "Ukuran saya", bukan kolom teks bebas.
    # Nilai awal otomatis mengambil ukuran terakhir pelanggan untuk jenis pakaian tersebut.
    jenis_ukuran_pesanan = None
    data_ukuran_pesanan = {}
    if layanan == "Jahit pakaian baru":
        st.markdown("#### Ukuran pakaian")
        st.caption(
            "Isi angka ukuran dalam cm. Jika pernah menyimpan ukuran di menu "
            "**Ukuran saya**, nilainya akan terisi otomatis dan tetap bisa diedit."
        )
        bagian_seragam = None
        bawahan_seragam = None
        if pakaian == "Seragam":
            bagian_seragam = st.selectbox(
                "Bagian seragam", ["Atasan", "Bawahan", "Keduanya"],
                key="pel_bagian_seragam_ukuran"
            )
            if bagian_seragam in ("Bawahan", "Keduanya"):
                bawahan_seragam = st.selectbox(
                    "Jenis bawahan seragam", JENIS_BAWAHAN_SERAGAM,
                    key="pel_bawahan_seragam_ukuran"
                )
        jenis_ukuran_pesanan, daftar_ukuran_pesanan = daftar_ukuran_pakaian(
            pakaian, bagian_seragam, bawahan_seragam
        )
        ukuran_terakhir_pelanggan = terakhir(u["id"]).get(jenis_ukuran_pesanan, {})
        with st.container(border=True):
            kolom_ukuran = st.columns(2)
            for i, nama_ukuran in enumerate(daftar_ukuran_pesanan):
                data_ukuran_pesanan[nama_ukuran] = kolom_ukuran[i % 2].number_input(
                    f"{nama_ukuran} (cm)",
                    min_value=0.0, max_value=300.0, step=0.5,
                    value=float(ukuran_terakhir_pelanggan.get(nama_ukuran, 0.0) or 0.0),
                    key=_ukuran_widget_key("pesanan_pelanggan", jenis_ukuran_pesanan, nama_ukuran)
                )
        data_ukuran_pesanan = {
            k: v for k, v in data_ukuran_pesanan.items() if v > 0
        }
    else:
        st.info(
            "Untuk layanan permak/perbaikan, cukup jelaskan bagian yang ingin "
            "dikerjakan. Penjahit dapat melakukan pengukuran saat pemeriksaan."
        )

    opsi_pj = ["Otomatis"] + [pj["id"] for pj in pilihan_tersedia]
    with st.form("form_pesanan_pelanggan", clear_on_submit=True):
        target = st.date_input(
            "Tanggal selesai yang diharapkan",
            value=date.today() + timedelta(days=7),
            min_value=date.today()
        )
        foto = st.file_uploader("Foto referensi (opsional)", type=["png", "jpg", "jpeg"], key="foto_pesanan_pelanggan")
        st.markdown("#### Penugasan penjahit")
        pilihan = st.radio(
            "Pilih penjahit",
            opsi_pj,
            format_func=lambda x: (
                "Pilih otomatis (sistem memilih penjahit dengan antrean paling sedikit)"
                if x == "Otomatis"
                else next(pj["nama"] for pj in pilihan_tersedia if pj["id"] == x)
            )
        )
        catatan = st.text_area("Catatan tambahan (opsional)")
        yakin_ukuran = st.checkbox(
            "Saya sudah memeriksa dan yakin ukuran yang dimasukkan sudah benar.",
            help="Ukuran tidak dapat diubah langsung setelah produksi dimulai. Ajukan perubahan sesegera mungkin melalui fitur Ubah Ukuran sebelum penjahit mulai mengerjakan."
        )
        st.caption("Penting: setelah proses produksi dimulai, perubahan ukuran perlu persetujuan penjahit dan dapat memengaruhi biaya serta waktu pengerjaan.")
        kirim = st.form_submit_button("Kirim permintaan pesanan", type="primary", use_container_width=True)

    if kirim:
        if not yakin_ukuran:
            st.error("Silakan konfirmasi terlebih dahulu bahwa ukuran sudah diperiksa.")
            return
        if not str(detail_pekerjaan).strip():
            st.error("Isi detail pekerjaan terlebih dahulu agar penjahit memahami pesanan.")
            return
        if pilihan == "Otomatis":
            penjahit_terpilih = min(pilihan_tersedia, key=lambda x: (beban[x["id"]], x["nama"]))
        else:
            penjahit_terpilih = next(pj for pj in pilihan_tersedia if pj["id"] == pilihan)

        jenis_pesanan = f"{layanan} - {pakaian}"
        isi_catatan = (
            f"Layanan: {layanan}\\nJenis pakaian: {pakaian}\\n"
            f"Detail pekerjaan: {str(detail_pekerjaan).strip()}\\n"
            f"Catatan tambahan: {catatan.strip() or '-'}"
        )
        if data_ukuran_pesanan:
            isi_catatan += (
                "\\nJenis ukuran: " + str(jenis_ukuran_pesanan)
                + "\\nDETAIL UKURAN (cm):\\n"
                + "\\n".join(f"{k}: {v:g} cm" for k, v in data_ukuran_pesanan.items())
            )
        else:
            isi_catatan += "\\nUkuran: belum diisi; penjahit dapat membantu pengukuran."

        id_baru = run(
            """INSERT INTO pesanan(
                pelanggan_id, jenis, catatan, tgl_selesai, status, total,
                bahan_siap, dibuat, foto, penjahit_id, dp_wajib, ukuran_confirmed
            ) VALUES(?,?,?,?, 'Menunggu konfirmasi', 0, 1, ?, ?, ?, 0, 1)""",
            (u["id"], jenis_pesanan, isi_catatan, str(target),
             str(date.today()), foto.getvalue() if foto else None, penjahit_terpilih["id"])
        )
        # Simpan ukuran dari pesanan ke Riwayat Ukuran agar otomatis dipakai
        # pada pemesanan berikutnya. Data yang sama tidak dibuat berulang.
        if layanan == "Jahit pakaian baru" and data_ukuran_pesanan:
            ukuran_terakhir = terakhir(u["id"]).get(jenis_ukuran_pesanan, {})
            if data_ukuran_pesanan != ukuran_terakhir:
                run(
                    "INSERT INTO ukuran(pelanggan_id,jenis,data,diisi_oleh,diperiksa,tgl) "
                    "VALUES(?,?,?,?,1,?)",
                    (
                        u["id"], jenis_ukuran_pesanan,
                        json.dumps(data_ukuran_pesanan), "pesanan",
                        str(date.today())
                    )
                )

        notif(penjahit_terpilih["id"],
              f"Ada permintaan pesanan baru dari {u['nama']}: {jenis_pesanan}. Periksa menu Pesanan Masuk.")
        catat(f"pelanggan mengirim permintaan pesanan #{id_baru}")
        flash(f"Permintaan pesanan berhasil dikirim ke {penjahit_terpilih['nama']}. Tunggu konfirmasi harga dan DP.")
        st.rerun()

# ---------- Pelanggan ----------
def pelanggan():
    u = st.session_state.user

    m = menu(
        ["Panduan Penggunaan", "Buat Pesanan", "Ukuran saya", "Pesanan & Nota", "Bantuan & Revisi", "WhatsApp Center", "Akun Saya"],
        {
            "Buat Pesanan": "add_shopping_cart",
            "Ukuran saya": "straighten",
            "Pesanan & Nota": "shopping_cart",
            "Panduan Penggunaan": "help",
            "Bantuan & Revisi": "support_agent",
            "WhatsApp Center": "chat",
            "Akun Saya": "lock"
        }
    )

    judul(m)

    if m == "Panduan Penggunaan":
        return halaman_panduan("pelanggan")
    if m == "WhatsApp Center":
        return halaman_whatsapp_center("pelanggan")

    # ======================================================
    # 1. AKUN SAYA
    # ======================================================
    if m == "Akun Saya":
        return halaman_akun()

    if m == "Buat Pesanan":
        form_pesanan_pelanggan()
        return

    if m == "Bantuan & Revisi":
        st.markdown("#### Persetujuan perubahan estimasi pengerjaan")
        usulan_tenggat = q("SELECT t.*,p.jenis,p.tgl_selesai,u.nama penjahit FROM perubahan_tenggat t JOIN pesanan p ON p.id=t.pesanan_id LEFT JOIN users u ON u.id=t.penjahit_id WHERE t.pelanggan_id=? AND t.status='Menunggu keputusan pelanggan' ORDER BY t.id DESC", (u["id"],))
        if not usulan_tenggat:
            st.caption("Tidak ada perubahan estimasi yang menunggu keputusan.")
        for ut in usulan_tenggat:
            with st.container(border=True):
                st.write(f"**Pesanan #{ut['pesanan_id']:04d} · {ut['jenis']}**")
                st.caption(f"Estimasi awal: {ut['target_awal']} · Penjahit: {ut['penjahit'] or '-'}")
                st.write(f"Alasan: {ut['alasan']}")
                st.info("Jika setuju, pilih tanggal penyelesaian baru melalui kalender. Jika tidak setuju, Anda dapat mengajukan pembatalan pesanan.")
                with st.form(f"pilih_tanggal_baru_{ut['id']}"):
                    tanggal_baru = st.date_input("Pilih tanggal penyelesaian baru", value=max(date.today()+timedelta(days=1), date.fromisoformat(ut["target_awal"]) if ut["target_awal"] else date.today()+timedelta(days=1)), min_value=date.today()+timedelta(days=1), key=f"tanggal_baru_{ut['id']}")
                    setuju_tenggat = st.form_submit_button("Setuju dan konfirmasi tanggal baru", type="primary")
                if setuju_tenggat:
                    run("UPDATE perubahan_tenggat SET status='Disetujui pelanggan',tanggal_baru=?,diputuskan_pada=? WHERE id=?", (str(tanggal_baru),datetime.now().isoformat(timespec="minutes"),ut["id"]))
                    run("UPDATE pesanan SET tgl_selesai=?,estimasi_awal=COALESCE(estimasi_awal,?) WHERE id=?", (str(tanggal_baru),ut["target_awal"],ut["pesanan_id"]))
                    notif(ut["penjahit_id"], f"Pelanggan menyetujui perubahan estimasi pesanan #{ut['pesanan_id']}. Tenggat baru: {tanggal_baru}.")
                    catat(f"pelanggan setuju tenggat baru pesanan {ut['pesanan_id']}")
                    flash("Tanggal penyelesaian baru berhasil disepakati.")
                    st.rerun()
                if st.button("Tidak setuju — ajukan pembatalan", key=f"tolak_tenggat_{ut['id']}"):
                    run("UPDATE perubahan_tenggat SET status='Ditolak pelanggan',diputuskan_pada=? WHERE id=?", (datetime.now().isoformat(timespec="minutes"),ut["id"]))
                    run("INSERT INTO pembatalan(pesanan_id,pemohon,alasan,status,dibuat_pada) VALUES(?,'Pelanggan',?,'Menunggu',?)", (ut["pesanan_id"],"Pelanggan tidak menyetujui perpanjangan waktu: "+ut["alasan"],datetime.now().isoformat(timespec="minutes")))
                    notif(ut["penjahit_id"], f"Pelanggan menolak perpanjangan waktu pesanan #{ut['pesanan_id']} dan mengajukan pembatalan. Mohon tinjau permintaan.")
                    catat(f"pelanggan menolak tenggat dan minta batal pesanan {ut['pesanan_id']}")
                    flash("Permintaan pembatalan dikirim kepada penjahit.", "warning")
                    st.rerun()
        st.divider()
        st.markdown("#### Ubah ukuran pesanan")
        pesanan_ukuran = pesanan_lengkap("p.pelanggan_id=?", (u["id"],))
        bisa_ubah = [x for x in pesanan_ukuran if x["status"] in ("Menunggu konfirmasi", "Menunggu DP", "Diterima")]
        if bisa_ubah:
            p_uk = st.selectbox("Pilih pesanan yang ingin diubah ukurannya", bisa_ubah, format_func=lambda x: f"#{x['id']:04d} · {x['jenis']} · {x['status']}", key="pilih_ubah_ukuran")
            st.caption("Perubahan ukuran hanya dapat diajukan sebelum tahap pemotongan dimulai. Penjahit akan memeriksa dan mengonfirmasi perubahan.")
            with st.form(f"ubah_ukuran_pesanan_{p_uk['id']}"):
                ukuran_baru_txt = st.text_area("Masukkan ukuran baru atau bagian yang ingin diubah", placeholder="Contoh: Lingkar dada 94 cm (sebelumnya 90 cm); panjang lengan 58 cm.")
                kirim_ukuran = st.form_submit_button("Ajukan perubahan ukuran", type="primary")
            if kirim_ukuran:
                if not ukuran_baru_txt.strip():
                    st.error("Masukkan rincian ukuran baru.")
                else:
                    run("INSERT INTO perubahan_ukuran(pesanan_id,pelanggan_id,penjahit_id,ukuran_lama,ukuran_baru,diajukan_pada,status) VALUES(?,?,?,?,?,?,'Menunggu pemeriksaan')", (p_uk["id"],u["id"],p_uk.get("penjahit_id"),p_uk.get("catatan") or "",ukuran_baru_txt.strip(),datetime.now().isoformat(timespec="minutes")))
                    if p_uk.get("penjahit_id"):
                        notif(p_uk["penjahit_id"], f"Perubahan ukuran baru diajukan oleh {u['nama']} untuk pesanan #{p_uk['id']}. Mohon segera periksa di menu Biaya & Perubahan.")
                    catat(f"pengajuan ubah ukuran pesanan {p_uk['id']}")
                    flash("Perubahan ukuran dikirim kepada penjahit untuk diperiksa.")
                    st.rerun()
        else:
            st.info("Tidak ada pesanan yang masih memenuhi syarat perubahan ukuran langsung. Jika produksi sudah dimulai, hubungi penjahit untuk membahas kemungkinan perubahan.")
        st.divider()
        st.markdown("#### Pengajuan pembatalan pesanan")
        pesanan_batal = [x for x in pesanan_ukuran if x["status"] in STATUS[:4] or x["status"] in ("Menunggu konfirmasi", "Menunggu DP")]
        if pesanan_batal:
            p_batal = st.selectbox("Pilih pesanan yang ingin dibatalkan", pesanan_batal, format_func=lambda x: f"#{x['id']:04d} · {x['jenis']} · {x['status']}", key="pilih_pesanan_batal")
            with st.form(f"form_batal_pelanggan_{p_batal['id']}"):
                alasan_batal = st.text_area("Alasan pembatalan")
                kirim_batal = st.form_submit_button("Ajukan pembatalan", type="secondary")
            if kirim_batal:
                if not alasan_batal.strip():
                    st.error("Tuliskan alasan pembatalan terlebih dahulu.")
                elif p_batal["status"] in ("Menunggu konfirmasi", "Menunggu DP") and p_batal["dibayar"] <= 0:
                    run("UPDATE pesanan SET status='Dibatalkan' WHERE id=? AND pelanggan_id=?", (p_batal["id"],u["id"]))
                    run("INSERT INTO pembatalan(pesanan_id,pemohon,alasan,status,dibuat_pada,diputuskan_pada) VALUES(?,'Pelanggan',?,'Disetujui',?,?)", (p_batal["id"],alasan_batal.strip(),datetime.now().isoformat(timespec="minutes"),datetime.now().isoformat(timespec="minutes")))
                    if p_batal.get("penjahit_id"):
                        notif(p_batal["penjahit_id"], f"Pesanan #{p_batal['id']} dibatalkan pelanggan sebelum pengerjaan dan tanpa pembayaran.")
                    catat(f"pembatalan langsung pelanggan pesanan {p_batal['id']}")
                    flash("Pesanan berhasil dibatalkan.", "info")
                    st.rerun()
                else:
                    run("INSERT INTO pembatalan(pesanan_id,pemohon,alasan,status,dibuat_pada) VALUES(?,'Pelanggan',?,'Menunggu',?)", (p_batal["id"],alasan_batal.strip(),datetime.now().isoformat(timespec="minutes")))
                    if p_batal.get("penjahit_id"):
                        notif(p_batal["penjahit_id"], f"Pelanggan mengajukan pembatalan pesanan #{p_batal['id']}. Mohon tinjau permintaan melalui menu Biaya & Perubahan.")
                    catat(f"pengajuan pembatalan pelanggan pesanan {p_batal['id']}")
                    flash("Permintaan pembatalan dikirim kepada penjahit untuk ditinjau.", "warning")
                    st.rerun()
        else:
            st.caption("Tidak ada pesanan aktif yang dapat diajukan pembatalan.")
        st.divider()
        st.markdown("#### Pengajuan komplain atau revisi jahitan")
        st.caption("Komplain hasil jahitan standar hanya dapat diajukan maksimal 2 jam sejak pakaian benar-benar diterima. Pastikan penerimaan sudah dikonfirmasi di aplikasi.")
        milik = pesanan_lengkap("p.pelanggan_id=?", (u["id"],))
        kandidat = [x for x in milik if x["status"] == "Diambil"]
        if not kandidat:
            st.info("Belum ada pesanan yang tercatat telah diserahkan.")
        else:
            pilih_rev = st.selectbox("Pilih pesanan", kandidat, format_func=lambda x: f"#{x['id']:04d} · {x['jenis']}", key="pilih_pesanan_revisi")
            diterima = pilih_rev.get("tanggal_diterima")
            if not diterima:
                st.warning("Waktu penerimaan belum tercatat. Hubungi penjahit untuk mencatat waktu penerimaan terlebih dahulu.")
            else:
                try:
                    batas_rev = datetime.fromisoformat(diterima) + timedelta(hours=2)
                    sisa_waktu = batas_rev - datetime.now()
                    if sisa_waktu.total_seconds() > 0:
                        st.success(f"Pengajuan komplain masih tersedia sampai {batas_rev:%d-%m-%Y %H:%M}.")
                        with st.form(f"ajukan_revisi_{pilih_rev['id']}"):
                            bagian_rev = st.text_input("Bagian yang perlu diperbaiki")
                            keluhan_rev = st.text_area("Jelaskan ketidaksesuaian")
                            kirim_rev = st.form_submit_button("Kirim pengajuan revisi", type="primary")
                        if kirim_rev:
                            if not keluhan_rev.strip():
                                st.error("Jelaskan keluhan terlebih dahulu.")
                            else:
                                run("INSERT INTO pengajuan_revisi(pesanan_id,pelanggan_id,penjahit_id,keluhan,bagian,diajukan_pada,status) VALUES(?,?,?,?,?,?,'Menunggu')", (pilih_rev["id"],u["id"],pilih_rev.get("penjahit_id"),keluhan_rev.strip(),bagian_rev.strip(),datetime.now().isoformat(timespec="minutes")))
                                if pilih_rev.get("penjahit_id"):
                                    notif(pilih_rev["penjahit_id"], f"Komplain/revisi baru dari {u['nama']} untuk pesanan #{pilih_rev['id']}: {keluhan_rev.strip()}")
                                catat(f"pelanggan mengajukan revisi pesanan {pilih_rev['id']}")
                                flash("Pengajuan revisi berhasil dikirim kepada penjahit.")
                                st.rerun()
                    else:
                        st.error("Batas pengajuan komplain 2 jam telah terlewati. Pengajuan revisi standar tidak lagi tersedia.")
                except Exception:
                    st.warning("Waktu penerimaan belum dapat dibaca. Silakan hubungi penjahit.")
        return

    # Mengambil seluruh pesanan milik pelanggan yang login
    pp = pesanan_lengkap("p.pelanggan_id=?", (u["id"],))

    # ======================================================
    # 2. RINGKASAN PELANGGAN
    # ======================================================
    metrik([
        M(
            "Pesanan aktif",
            ang(sum(p["aktif"] for p in pp)),
            DENIM,
            "keranjang",
            "Sedang dikerjakan"
        ),
        M(
            "Sisa tagihan",
            rp(sum(
                p["sisa"] for p in pp
                if p["sisa"] > 0 and (p["status"] in STATUS or p["status"] == "Menunggu DP")
            )),
            MARUN,
            "uang",
            "Belum lunas"
        ),
        M(
            "Jenis ukuran tersimpan",
            ang(len(terakhir(u["id"]))),
            TOSCA,
            "ukur",
            "Tidak perlu ukur ulang"
        )
    ])

    # Notifikasi pesanan siap diambil
    for o in pp:
        if o["status"] == "Siap diambil":
            st.success(
                f"{o['jenis']} Anda sudah siap diambil."
                + (
                    f" Sisa tagihan {rp(o['sisa'])}."
                    if o["sisa"] > 0
                    else " Sudah lunas."
                )
            )

    # ======================================================
    # 3. UKURAN SAYA
    # ======================================================
    if m == "Ukuran saya":

        st.info(
            "Cara mengukur: pakai pita ukur, pakaian tipis, "
            "satuan cm, jangan terlalu ditarik. "
            "Ukuran lebih dari setahun sebaiknya diperbarui."
        )

        # Form pengisian ukuran
        r = form_ukuran("ukuran_c", terakhir(u["id"]))

        if r:
            run(
                "INSERT INTO ukuran(pelanggan_id,jenis,data,diisi_oleh,diperiksa,tgl) "
                "VALUES(?,?,?,?,0,?)",
                (
                    u["id"],
                    r[0],
                    json.dumps(r[1]),
                    "pelanggan",
                    str(date.today())
                )
            )

            notif_role(
                "penjahit",
                f"Ukuran {r[0]} baru dari {u['nama']} menunggu diperiksa."
            )

            flash(
                "Ukuran terkirim, menunggu diperiksa penjahit. "
                "Hasilnya akan muncul di notifikasi."
            )

            st.rerun()

        # Riwayat ukuran pelanggan
        st.markdown("#### Riwayat ukuran")

        riwayat_ukuran = q(
            "SELECT * FROM ukuran WHERE pelanggan_id=? ORDER BY id DESC",
            (u["id"],)
        )

        if not riwayat_ukuran:
            st.caption("Belum ada riwayat ukuran. Silakan isi formulir ukuran terlebih dahulu.")

        for x in riwayat_ukuran:
            status_ukuran = (
                ":green[●] sudah diperiksa"
                if x["diperiksa"] == 1
                else ":orange[●] menunggu diperiksa"
                if x["diperiksa"] == 0
                else ":gray[●] versi lama"
            )

            with st.expander(
                f"{x['jenis']} - {x['tgl']} - {status_ukuran}"
            ):
                data_ukuran = json.loads(x["data"])
                st.table({
                    k: [f"{v} cm"]
                    for k, v in data_ukuran.items()
                })

    # ======================================================
    # 4. PESANAN & NOTA
    # ======================================================
    elif m == "Pesanan & Nota":

        st.markdown("#### Riwayat pesanan")

        if not pp:
            st.info("Belum ada pesanan.")

        for p in pp:
            with st.container(border=True):
                st.markdown(f"**{p['jenis']}** · target selesai {p['tgl_selesai']}")
                st.caption(f"Penjahit: {p.get('penjahit_nama') or 'Belum ditentukan'}")
                if p["status"] in STATUS:
                    stepper(p["status"])
                elif p["status"] == "Menunggu konfirmasi":
                    st.info("Permintaan terkirim. Penjahit sedang memeriksa detail dan menyiapkan harga serta DP.")
                elif p["status"] == "Menunggu DP":
                    st.warning(
                        f"Menunggu pembayaran DP wajib sebesar {rp(p['dp_wajib'])}. "
                        f"Total pesanan {rp(p['total'])}. Pengerjaan dimulai setelah penjahit mengonfirmasi DP diterima."
                    )
                else:
                    st.caption(f"Status: {p['status']}")
                if p.get("metode_serah"):
                    st.caption(f"Metode penyerahan: {p['metode_serah']} · Tanggal: {p.get('tanggal_kirim') or '-'}")
                if p.get("tanggal_diterima"):
                    st.caption(f"Diterima pelanggan: {p['tanggal_diterima']}")
                perubahan = q("SELECT * FROM perubahan_harga WHERE pesanan_id=? ORDER BY id", (p["id"],))
                if perubahan:
                    with st.expander("Riwayat perubahan harga"):
                        for ph in perubahan:
                            st.write(f"{ph['dibuat_pada']} · {ph['alasan']} · {rp(ph['harga_lama'])} + {rp(ph['tambahan'])} = {rp(ph['harga_baru'])}")
                            st.caption(f"Persetujuan melalui {ph['metode_persetujuan']} — {ph['status_persetujuan']}")
                if p["total"] > 0:
                    nota(p, "c")


# ---------- Admin ----------
def admin():
    m = menu(
        ["Panduan Penggunaan", "WhatsApp Center", "Akun", "Keuangan, Fee & Operasional", "Backup & Restore", "Laporan", "Log", "Akun Saya"],
        {
            "Akun": "manage_accounts",
            "WhatsApp Center": "chat",
            "Keuangan, Fee & Operasional": "account_balance",
            "Backup & Restore": "backup",
            "Laporan": "inbox",
            "Log": "history",
            "Panduan Penggunaan": "help",
            "Akun Saya": "lock"
        }
    )

    judul(m)

    if m == "Panduan Penggunaan":
        return halaman_panduan("admin")
    if m == "WhatsApp Center":
        return halaman_whatsapp_center("admin")

    # ======================================================
    # 1. AKUN SAYA
    # ======================================================
    if m == "Akun Saya":
        return halaman_akun()

    # ======================================================
    # 2. RINGKASAN ADMIN
    # ======================================================
    def n1(sql, a=()):
        hasil = q(sql, a)
        return hasil[0]["n"] if hasil else 0

    metrik([
        M(
            "Akun aktif",
            ang(n1("SELECT COUNT(*) n FROM users WHERE aktif=1")),
            DENIM,
            "orang",
            "Semua peran"
        ),
        M(
            "Laporan baru",
            ang(n1("SELECT COUNT(*) n FROM laporan WHERE balasan IS NULL")),
            MARUN,
            "file",
            "Menunggu balasan"
        ),
        M(
            "File backup",
            ang(len(glob.glob("backup_*.db"))),
            TOSCA,
            "kotak",
            "Di folder aplikasi"
        ),
        M(
            "Aktivitas hari ini",
            ang(n1(
                "SELECT COUNT(*) n FROM log WHERE waktu LIKE ?",
                (str(date.today()) + "%",)
            )),
            KUNING,
            "jam",
            "Tercatat di log"
        )
    ])

    # ======================================================
    # 3. KELOLA AKUN
    # ======================================================
    if m == "Akun":

        st.markdown("#### Buat akun penjahit")

        st.caption(
            "Akun yang dibuat Admin langsung aktif dan otomatis muncul pada "
            "pilihan penjahit di formulir Buat Pesanan pelanggan."
        )
        with st.form("ap", clear_on_submit=True):
            c = st.columns(4)
            nama = c[0].text_input("Nama penjahit")
            username = c[1].text_input("Username")
            hp_penjahit = c[2].text_input("Nomor HP")
            password = c[3].text_input("Password awal", type="password")
            buat = st.form_submit_button("Buat akun penjahit", type="primary")

        if buat:
            nama_baru = nama.strip()
            username_baru = username.strip()
            hp_baru = hp_penjahit.strip()
            if not nama_baru or not username_baru or not hp_baru.isdigit() or not password:
                st.error("Lengkapi nama, username, nomor HP berupa angka, dan password.")
            elif len(password) < 6:
                st.error("Password minimal terdiri dari 6 karakter.")
            elif q(
                "SELECT 1 FROM users WHERE LOWER(TRIM(username))=LOWER(?) OR TRIM(hp)=?",
                (username_baru, hp_baru)
            ):
                st.error("Username atau nomor HP sudah digunakan akun lain.")
            else:
                id_penjahit_baru = run(
                    "INSERT INTO users(username,nama,hp,pw,role,aktif) VALUES(?,?,?,?, 'penjahit',1)",
                    (username_baru, nama_baru, hp_baru, hp(password))
                )
                notif_role(
                    "admin",
                    f"Admin menambahkan penjahit baru: {nama_baru} (@{username_baru})."
                )
                catat(f"admin membuat akun penjahit {username_baru}")
                flash(
                    f"Akun {nama_baru} berhasil dibuat dan langsung tersedia di pilihan penjahit pelanggan."
                )
                st.rerun()

        st.divider()
        st.markdown("#### Daftar akun pengguna")

        daftar_akun = q(
            "SELECT * FROM users ORDER BY role, nama"
        )

        if not daftar_akun:
            st.info("Belum ada akun pengguna.")

        for a in daftar_akun:

            with st.container(border=True):
                c = st.columns([3, 2, 2, 3])

                c[0].write(
                    f"{':green[●]' if a['aktif'] else ':gray[●]'} "
                    f"**{a['nama']}**"
                )
                c[0].caption(a["username"])

                c[1].write(a["role"].capitalize())

                if a["role"] != "admin":

                    if c[2].button(
                        "Nonaktifkan" if a["aktif"] else "Aktifkan",
                        key=f"t{a['id']}"
                    ):
                        run(
                            "UPDATE users SET aktif=? WHERE id=?",
                            (
                                0 if a["aktif"] else 1,
                                a["id"]
                            )
                        )

                        catat(f"toggle {a['username']}")
                        st.rerun()

                    with c[3].popover("Reset password"):
                        password_baru = st.text_input(
                            "Password baru",
                            key=f"r{a['id']}",
                            type="password"
                        )

                        if st.button(
                            "Simpan password",
                            key=f"rs{a['id']}"
                        ):
                            if len(password_baru) < 6:
                                st.error(
                                    "Password minimal 6 karakter."
                                )
                            else:
                                run(
                                    "UPDATE users SET pw=? WHERE id=?",
                                    (hp(password_baru), a["id"])
                                )

                                catat(
                                    f"reset {a['username']}"
                                )

                                st.success(
                                    "Password berhasil diubah."
                                )

    # ======================================================
    # KEUANGAN, PEMBAGIAN FEE, DAN BIAYA OPERASIONAL
    # ======================================================
    if m == "Keuangan, Fee & Operasional":
        st.markdown("#### Ringkasan keuangan pengelola Jahitin ID")
        st.caption(
            "Fee admin dihitung 10% dari nilai jasa/total pesanan yang tidak dibatalkan. "
            "Pembagian dicatat sebagai perhitungan manual; aplikasi tidak memotong saldo "
            "penjahit dan tidak mengirim transfer otomatis. Hosting dan domain dicatat "
            "terpisah sebagai biaya operasional."
        )

        fee_cfg = q("SELECT nilai FROM admin_pengaturan WHERE kunci='fee_admin_persen'")
        try:
            fee_persen = float(fee_cfg[0]["nilai"]) if fee_cfg else 10.0
        except (TypeError, ValueError, IndexError):
            fee_persen = 10.0
        fee_persen = min(max(fee_persen, 0.0), 100.0)

        orders = q("""SELECT p.id, p.jenis, p.total, p.status, p.tgl_selesai,
                           u.nama pelanggan, pj.nama penjahit,
                           COALESCE((SELECT SUM(b.jumlah) FROM bayar b WHERE b.pesanan_id=p.id),0) dibayar
                    FROM pesanan p JOIN users u ON u.id=p.pelanggan_id
                    LEFT JOIN users pj ON pj.id=p.penjahit_id
                    ORDER BY p.id DESC""")
        transaksi = q("""SELECT b.id, b.pesanan_id, b.jumlah, b.tipe, b.tgl,
                              p.jenis, p.status status_pesanan,
                              u.nama pelanggan, pj.nama penjahit
                       FROM bayar b JOIN pesanan p ON p.id=b.pesanan_id
                       JOIN users u ON u.id=p.pelanggan_id
                       LEFT JOIN users pj ON pj.id=p.penjahit_id
                       ORDER BY b.id DESC""")
        transaksi_nyata = [x for x in transaksi if not str(x.get("tipe") or "").startswith("Simulasi")]
        total_masuk = sum(int(x["jumlah"] or 0) for x in transaksi_nyata)
        total_simulasi = sum(int(x["jumlah"] or 0) for x in transaksi if str(x.get("tipe") or "").startswith("Simulasi"))
        refund_row = q("SELECT COALESCE(SUM(jumlah),0) n FROM refund")
        refund_total = int(refund_row[0]["n"] or 0) if refund_row else 0
        biaya_produksi_row = q("SELECT COALESCE(SUM(total),0) n FROM biaya_produksi WHERE tahap='Aktual'")
        biaya_produksi_total = int(biaya_produksi_row[0]["n"] or 0) if biaya_produksi_row else 0
        expenses = q("SELECT * FROM admin_pengeluaran ORDER BY tanggal DESC, id DESC")
        total_pengeluaran = sum(int(x["jumlah"] or 0) for x in expenses)

        pesanan_dikenakan_fee = [
            o for o in orders
            if o["status"] not in BATAL and int(o["total"] or 0) > 0
        ]
        nilai_jasa_total = sum(max(int(o["total"] or 0), 0) for o in pesanan_dikenakan_fee)
        fee_admin_total = round(nilai_jasa_total * fee_persen / 100)
        bagian_penjahit_total = nilai_jasa_total - fee_admin_total
        saldo_pengelola_estimasi = fee_admin_total - total_pengeluaran

        # Dashboard visual keuangan: seluruh angka tetap dihitung dari database.
        st.markdown("""
        <div style="background:linear-gradient(115deg,#123b32 0%,#1f5b49 62%,#b18b45 150%);padding:25px 28px;border-radius:18px;margin:4px 0 18px 0;color:white;">
          <div style="font-size:11px;letter-spacing:2px;text-transform:uppercase;opacity:.82;">JAHITIN ID · FINANCIAL OVERVIEW</div>
          <div style="font-size:27px;font-weight:750;margin-top:7px;">Pusat Kendali Keuangan</div>
          <div style="font-size:13px;opacity:.86;margin-top:5px;">Pantau arus pembayaran, pembagian fee, dan biaya operasional dalam satu tampilan.</div>
        </div>
        """, unsafe_allow_html=True)
        metrik([
            M("Pembayaran nyata", rp(total_masuk), DENIM, "uang", "Di luar transaksi simulasi"),
            M("Estimasi fee admin", rp(fee_admin_total), MARUN, "payments", f"Porsi {fee_persen:g}%"),
            M("Biaya operasional", rp(total_pengeluaran), KUNING, "receipt_long", "Hosting, domain, lainnya"),
            M("Estimasi saldo admin", rp(saldo_pengelola_estimasi), TOSCA, "account_balance", "Fee dikurangi operasional")
        ])

        k1, k2, k3 = st.columns(3)
        k1.metric("Bagian penjahit · estimasi", rp(bagian_penjahit_total))
        k2.metric("Refund tercatat", rp(refund_total))
        k3.metric("Biaya produksi aktual", rp(biaya_produksi_total))

        st.markdown("#### Tren arus keuangan")
        st.caption("Grafik menggunakan transaksi pembayaran nyata dan biaya operasional yang tercatat. Periode ditampilkan per bulan selama 6 bulan terakhir.")
        today_month = date.today().replace(day=1)
        months = []
        for back in range(5, -1, -1):
            month_num = today_month.month - back
            year_num = today_month.year
            while month_num <= 0:
                month_num += 12
                year_num -= 1
            months.append(date(year_num, month_num, 1))
        month_keys = [x.strftime("%Y-%m") for x in months]
        month_labels = [x.strftime("%b %Y") for x in months]

        def _bulan_key(nilai):
            teks = str(nilai or "")[:10]
            for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%Y/%m/%d"):
                try:
                    return datetime.strptime(teks, fmt).strftime("%Y-%m")
                except ValueError:
                    pass
            return ""

        masuk_bulanan = {k: 0 for k in month_keys}
        biaya_bulanan = {k: 0 for k in month_keys}
        for trx in transaksi_nyata:
            key_bulan = _bulan_key(trx.get("tgl"))
            if key_bulan in masuk_bulanan:
                masuk_bulanan[key_bulan] += int(trx.get("jumlah") or 0)
        for biaya in expenses:
            key_bulan = _bulan_key(biaya.get("tanggal"))
            if key_bulan in biaya_bulanan:
                biaya_bulanan[key_bulan] += int(biaya.get("jumlah") or 0)
        fee_bulanan = [round(masuk_bulanan[k] * fee_persen / 100) for k in month_keys]
        tren_df = pd.DataFrame({
            "Periode": month_labels,
            "Pembayaran masuk": [masuk_bulanan[k] for k in month_keys],
            "Estimasi fee admin": fee_bulanan,
            "Biaya operasional": [biaya_bulanan[k] for k in month_keys],
        }).set_index("Periode")
        kiri_grafik, kanan_grafik = st.columns([1.65, 1])
        with kiri_grafik:
            st.markdown("**Arus uang per bulan**")
            st.line_chart(tren_df, use_container_width=True, height=300)
        with kanan_grafik:
            st.markdown("**Komposisi pembagian jasa**")
            komposisi_df = pd.DataFrame({"Alokasi": [fee_admin_total, bagian_penjahit_total]}, index=["Fee admin", "Bagian penjahit"])
            st.bar_chart(komposisi_df, use_container_width=True, height=300)
            st.caption(f"Fee admin {fee_persen:g}% · Penjahit {100-fee_persen:g}% dari nilai jasa pesanan.")

        kiri_biaya, kanan_ringkas = st.columns([1, 1])
        with kiri_biaya:
            st.markdown("**Pengeluaran berdasarkan kategori**")
            kategori_biaya = {}
            for biaya in expenses:
                nama_kategori = str(biaya.get("kategori") or "Lainnya")
                kategori_biaya[nama_kategori] = kategori_biaya.get(nama_kategori, 0) + int(biaya.get("jumlah") or 0)
            if kategori_biaya:
                biaya_df = pd.DataFrame({"Nominal (Rp)": list(kategori_biaya.values())}, index=list(kategori_biaya.keys()))
                st.bar_chart(biaya_df, use_container_width=True, height=220)
            else:
                st.info("Belum ada pengeluaran operasional untuk divisualisasikan.")
        with kanan_ringkas:
            st.markdown("**Ikhtisar pembagian**")
            st.write(f"Nilai jasa pesanan: **{rp(nilai_jasa_total)}**")
            st.write(f"Estimasi hak admin: **{rp(fee_admin_total)}**")
            st.write(f"Estimasi bagian penjahit: **{rp(bagian_penjahit_total)}**")
            st.write(f"Saldo estimasi setelah operasional: **{rp(saldo_pengelola_estimasi)}**")

        st.info(
            "Catatan perhitungan: fee admin dan bagian penjahit merupakan estimasi dari nilai total jasa pesanan yang tidak dibatalkan. "
            "Biaya produksi aktual dicatat terpisah dan tidak otomatis mengubah dasar fee. "
            "Aplikasi tidak memotong saldo atau mengirim transfer otomatis; pembayaran/pembagian tetap dilakukan manual."
        )

        with st.expander("Pengaturan persentase fee admin", expanded=False):
            fee_baru = st.number_input(
                "Persentase fee admin (%)", min_value=0.0, max_value=100.0,
                value=float(fee_persen), step=0.5, key="fee_admin_edit_integrasi"
            )
            st.caption(
                f"Contoh nilai jasa Rp150.000: fee admin {rp(round(150000*fee_baru/100))}; "
                f"bagian penjahit {rp(150000-round(150000*fee_baru/100))}."
            )
            if st.button("Simpan pengaturan fee", type="primary", key="simpan_fee_admin_integrasi"):
                run(
                    "INSERT INTO admin_pengaturan(kunci,nilai) VALUES('fee_admin_persen',?) "
                    "ON CONFLICT(kunci) DO UPDATE SET nilai=excluded.nilai",
                    (str(fee_baru),)
                )
                catat(f"mengubah persentase fee admin menjadi {fee_baru:g}%")
                flash("Persentase fee admin berhasil disimpan.")
                st.rerun()

        st.divider()
        st.markdown("#### Rincian pembagian fee per pesanan")
        if pesanan_dikenakan_fee:
            rincian_fee = []
            for o in pesanan_dikenakan_fee:
                dasar = max(int(o["total"] or 0), 0)
                fee_order = round(dasar * fee_persen / 100)
                rincian_fee.append({
                    "ID Pesanan": o["id"],
                    "Pelanggan": o["pelanggan"],
                    "Penjahit": o["penjahit"] or "Belum ditentukan",
                    "Nilai jasa": rp(dasar),
                    "Fee admin": rp(fee_order),
                    "Bagian penjahit": rp(dasar-fee_order),
                    "Status": o["status"],
                    "Dibayar pelanggan": rp(o["dibayar"]),
                })
            st.dataframe(rincian_fee, use_container_width=True, hide_index=True)
        else:
            st.info("Belum ada pesanan aktif/nonbatal yang dapat dihitung fee-nya.")

        st.divider()
        st.markdown("#### Riwayat transaksi pembayaran pelanggan")
        if transaksi:
            import csv
            f1, f2, f3 = st.columns(3)
            pilihan_tipe = f1.selectbox(
                "Jenis pembayaran", ["Semua"] + sorted({str(x["tipe"] or "-") for x in transaksi}),
                key="admin_filter_tipe_integrasi"
            )
            pilihan_penjahit = f2.selectbox(
                "Penjahit", ["Semua"] + sorted({str(x["penjahit"] or "Belum ditentukan") for x in transaksi}),
                key="admin_filter_penjahit_integrasi"
            )
            rentang = f3.date_input(
                "Rentang tanggal transaksi",
                value=(date.today()-timedelta(days=30), date.today()),
                key="admin_filter_tanggal_integrasi"
            )
            transaksi_tampil = list(transaksi)
            if isinstance(rentang, (tuple, list)) and len(rentang) == 2:
                mulai, akhir = [x.isoformat() for x in rentang]
                transaksi_tampil = [x for x in transaksi_tampil if mulai <= str(x["tgl"] or "")[:10] <= akhir]
            if pilihan_tipe != "Semua":
                transaksi_tampil = [x for x in transaksi_tampil if str(x["tipe"] or "-") == pilihan_tipe]
            if pilihan_penjahit != "Semua":
                transaksi_tampil = [x for x in transaksi_tampil if (x["penjahit"] or "Belum ditentukan") == pilihan_penjahit]
            st.metric("Total sesuai filter", rp(sum(int(x["jumlah"] or 0) for x in transaksi_tampil)))
            st.dataframe([{
                "ID Transaksi": x["id"], "ID Pesanan": x["pesanan_id"],
                "Tanggal": x["tgl"], "Pelanggan": x["pelanggan"],
                "Penjahit": x["penjahit"] or "-", "Jenis Pesanan": x["jenis"],
                "Jenis Pembayaran": x["tipe"], "Nominal": rp(x["jumlah"]),
                "Status pesanan": x["status_pesanan"]
            } for x in transaksi_tampil], use_container_width=True, hide_index=True)
            csv_buffer = io.StringIO()
            kolom_csv = ["ID Transaksi", "ID Pesanan", "Tanggal", "Pelanggan", "Penjahit", "Jenis Pesanan", "Jenis Pembayaran", "Nominal", "Status pesanan"]
            writer = csv.DictWriter(csv_buffer, fieldnames=kolom_csv)
            writer.writeheader()
            for x in transaksi_tampil:
                writer.writerow({
                    "ID Transaksi": x["id"], "ID Pesanan": x["pesanan_id"],
                    "Tanggal": x["tgl"], "Pelanggan": x["pelanggan"],
                    "Penjahit": x["penjahit"] or "-", "Jenis Pesanan": x["jenis"],
                    "Jenis Pembayaran": x["tipe"], "Nominal": int(x["jumlah"] or 0),
                    "Status pesanan": x["status_pesanan"]
                })
            st.download_button(
                "Unduh transaksi CSV", csv_buffer.getvalue().encode("utf-8-sig"),
                file_name="transaksi_jahitin_id.csv", mime="text/csv"
            )
        else:
            st.info("Belum ada transaksi pembayaran pelanggan yang tercatat.")
        if total_simulasi:
            st.caption(f"Transaksi simulasi yang dikecualikan dari penerimaan nyata: {rp(total_simulasi)}.")

        st.divider()
        st.markdown("#### Hosting, domain, dan pengeluaran operasional")
        with st.form("form_pengeluaran_admin_integrasi", clear_on_submit=True):
            a, b, c = st.columns(3)
            kategori = a.selectbox("Kategori", ["Hosting", "Domain", "Operasional lainnya"])
            penyedia = b.text_input("Penyedia / nama biaya", placeholder="Contoh: layanan hosting")
            jumlah_teks = c.text_input("Nominal (Rp)", value="0", help="Contoh: 100000 atau 100.000")
            jumlah_digit = re.sub(r"[^0-9]", "", jumlah_teks or "")
            jumlah = int(jumlah_digit) if jumlah_digit else 0
            d, e = st.columns(2)
            tanggal_biaya = d.date_input("Tanggal pembayaran", value=date.today(), key="tanggal_biaya_integrasi")
            periode = e.text_input("Periode", placeholder="Contoh: Desember 2026 / tahunan")
            keterangan = st.text_area("Keterangan", placeholder="Opsional")
            simpan_biaya = st.form_submit_button("Simpan pengeluaran", type="primary")
        if simpan_biaya:
            if jumlah <= 0:
                st.error("Nominal pengeluaran harus lebih dari Rp0.")
            elif not penyedia.strip():
                st.error("Isi penyedia atau nama biaya.")
            else:
                run(
                    "INSERT INTO admin_pengeluaran(kategori,penyedia,jumlah,periode,tanggal,keterangan,dibuat_oleh) VALUES(?,?,?,?,?,?,?)",
                    (kategori, penyedia.strip(), jumlah, periode.strip(), tanggal_biaya.isoformat(),
                     keterangan.strip(), st.session_state.get("user", {}).get("username", "admin"))
                )
                catat(f"mencatat pengeluaran {kategori} {rp(jumlah)}")
                flash("Pengeluaran operasional berhasil dicatat.")
                st.rerun()

        if expenses:
            st.dataframe([{
                "Tanggal": x["tanggal"], "Kategori": x["kategori"],
                "Penyedia": x["penyedia"] or "-", "Nominal": rp(x["jumlah"]),
                "Periode": x["periode"] or "-", "Keterangan": x["keterangan"] or "-"
            } for x in expenses], use_container_width=True, hide_index=True)
            with st.expander("Koreksi pengeluaran yang sudah dicatat"):
                opsi_biaya = {
                    f"#{x['id']} · {x['kategori']} · {x['penyedia'] or '-'} · {rp(x['jumlah'])} · {x['tanggal']}": x
                    for x in expenses
                }
                pilihan_biaya = st.selectbox(
                    "Pilih pengeluaran", list(opsi_biaya.keys()), key="pilih_biaya_edit_integrasi"
                )
                biaya_edit = opsi_biaya[pilihan_biaya]
                with st.form("form_edit_pengeluaran_admin_integrasi"):
                    nominal_edit_teks = st.text_input("Nominal yang benar (Rp)", value=str(biaya_edit["jumlah"]))
                    keterangan_edit = st.text_input("Keterangan", value=biaya_edit["keterangan"] or "")
                    simpan_edit = st.form_submit_button("Simpan koreksi")
                if simpan_edit:
                    nominal_edit_digit = re.sub(r"[^0-9]", "", nominal_edit_teks or "")
                    nominal_edit = int(nominal_edit_digit) if nominal_edit_digit else 0
                    if nominal_edit <= 0:
                        st.error("Nominal harus lebih dari Rp0.")
                    else:
                        run(
                            "UPDATE admin_pengeluaran SET jumlah=?, keterangan=? WHERE id=?",
                            (nominal_edit, keterangan_edit.strip(), biaya_edit["id"])
                        )
                        catat(f"mengoreksi pengeluaran #{biaya_edit['id']} menjadi {rp(nominal_edit)}")
                        flash("Data pengeluaran berhasil dikoreksi.")
                        st.rerun()
        else:
            st.caption("Belum ada biaya hosting, domain, atau pengeluaran operasional yang dicatat.")
        return

    # ======================================================
    # 4. BACKUP & RESTORE
    # ======================================================
    elif m == "Backup & Restore":

        st.markdown("#### Pengelolaan database")

        if st.session_state.get("_err_backup"):
            st.error(
                "Backup otomatis gagal: "
                + st.session_state["_err_backup"]
            )

        daftar_file_backup = daftar_backup()

        if daftar_file_backup:
            backup_terakhir = datetime.fromtimestamp(
                os.path.getmtime(daftar_file_backup[0])
            )

            st.info(
                f"Backup berkala otomatis setiap {BACKUP_HARI} hari. "
                f"Maksimal {BACKUP_MAKS} salinan terakhir disimpan.\n\n"
                f"Terakhir: {backup_terakhir:%d-%m-%Y %H:%M}\n\n"
                f"Perkiraan berikutnya: "
                f"{(backup_terakhir + timedelta(days=BACKUP_HARI)):%d-%m-%Y}"
            )
        else:
            st.info(
                "Belum tersedia file backup. "
                "Silakan buat backup pertama."
            )

        if st.button(
            "Buat backup sekarang",
            type="primary",
            icon=":material/backup:"
        ):
            nama_backup = buat_backup("manual")
            flash(f"Backup berhasil dibuat: {nama_backup}")
            st.rerun()

        st.divider()
        st.markdown("#### Pulihkan database")

        if daftar_file_backup:

            file_pilihan = st.selectbox(
                "Pilih file backup",
                daftar_file_backup,
                format_func=lambda x: (
                    f"{x} "
                    f"({datetime.fromtimestamp(os.path.getmtime(x)):%d-%m-%Y %H:%M})"
                )
            )

            konfirmasi = st.checkbox(
                "Saya memahami bahwa data saat ini akan diganti "
                "dengan data dari file backup yang dipilih."
            )

            if st.button(
                "Restore data dari backup ini",
                disabled=not konfirmasi,
                icon=":material/restore:"
            ):
                try:
                    # Membuat salinan pengaman sebelum restore
                    buat_backup("pengaman sebelum restore")

                    # Memulihkan database melalui API SQLite
                    # agar lebih aman pada Windows
                    sumber = sqlite3.connect(file_pilihan)
                    tujuan = sqlite3.connect(DB)

                    try:
                        sumber.backup(tujuan)
                    finally:
                        tujuan.close()
                        sumber.close()

                    init()

                    catat("restore " + file_pilihan)

                    notif_role(
                        "penjahit",
                        "Admin memulihkan data dari backup. "
                        "Periksa kembali data terakhir Anda."
                    )

                    flash(
                        f"Data berhasil dipulihkan dari {file_pilihan}."
                    )

                    st.rerun()

                except (sqlite3.Error, OSError) as e:
                    st.error(f"Restore gagal: {e}")

        else:
            st.warning(
                "Tidak ada file backup yang dapat dipulihkan."
            )

        st.divider()
        st.markdown("#### Unduh database")

        with open(DB, "rb") as file_database:
            st.download_button(
                "Unduh database",
                file_database.read(),
                "siapjahit.db",
                mime="application/octet-stream"
            )

    # ======================================================
    # 5. LAPORAN PENJAHIT
    # ======================================================
    elif m == "Laporan":

        st.markdown("#### Daftar laporan")

        laporan = q(
            """
            SELECT
                l.*,
                u.nama AS t_nama,
                u.hp AS t_hp
            FROM laporan l
            LEFT JOIN users u ON u.id = l.target
            ORDER BY
                (l.balasan IS NOT NULL),
                l.id DESC
            """
        )

        if not laporan:
            st.info("Belum ada laporan dari penjahit.")

        for l in laporan:

            jenis_laporan = l["jenis"] or "Umum"
            aksi = (
                bool(l["target"])
                and jenis_laporan in JENIS_AKUN
            )

            indikator = (
                ":green[●]"
                if l["balasan"]
                else ":red[●]"
            )

            identitas = (
                f" - {l['t_nama']} ({l['t_hp']})"
                if l["t_nama"]
                else ""
            )

            judul_laporan = (
                f"{indikator} #{l['id']} {jenis_laporan}"
                f"{identitas} · dari {l['dari']} ({l['tgl']})"
            )

            with st.expander(
                judul_laporan,
                expanded=not bool(l["balasan"])
            ):

                st.markdown("**Isi laporan**")
                st.write(l["pesan"])

                if l["balasan"]:

                    st.success(
                        f"Dibalas pada {l['tgl_balas']}: "
                        f"{l['balasan']}"
                    )

                else:

                    with st.form(f"bl{l['id']}"):

                        catatan = st.text_area(
                            "Catatan balasan"
                            + (" (opsional)" if aksi else ""),
                            key=f"tb{l['id']}"
                        )

                        kirim = st.form_submit_button(
                            "Jalankan aksi & kirim balasan"
                            if aksi
                            else "Kirim balasan",
                            type="primary"
                        )

                        if kirim:

                            if balas_laporan(l, catatan):
                                flash(
                                    f"Laporan #{l['id']} berhasil "
                                    "diproses dan penjahit diberi tahu."
                                )
                                st.rerun()

                            else:
                                st.error(
                                    "Tulis catatan balasan terlebih dahulu."
                                )

    # ======================================================
    # 6. LOG AKTIVITAS
    # ======================================================
    elif m == "Log":

        st.markdown("#### Riwayat aktivitas sistem")

        riwayat_log = q(
            """
            SELECT waktu, aktor, aksi
            FROM log
            ORDER BY id DESC
            LIMIT 200
            """
        )

        if riwayat_log:
            st.dataframe(
                riwayat_log,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Belum ada aktivitas yang tercatat.")



# ---------- Router ----------

# ======================================================
# 1. PENGECEKAN LOGIN
# ======================================================
if "user" not in st.session_state:

    if "_halaman_awal" not in st.session_state:
        st.session_state["_halaman_awal"] = "beranda"

    if st.session_state["_halaman_awal"] == "auth":

        kolom_kembali, ruang = st.columns([1, 5])

        with kolom_kembali:
            if st.button("Kembali ke Beranda", key="kembali_beranda"):
                st.session_state["_halaman_awal"] = "beranda"
                st.rerun()

        halaman_login()

    else:
        halaman_depan()

else:
    u = st.session_state.user

    # ==================================================
    # 2. SIDEBAR BRAND
    # ==================================================
    st.sidebar.markdown(
        """
        <div class="brand">
            <i class="lgi lg"></i>
            <div>
                <b>Jahitin ID</b>
                <small>Custom made for you</small>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ==================================================
    # 3. TOMBOL KELUAR
    # ==================================================
    if st.sidebar.button(
        "Keluar",
        icon=":material/logout:"
    ):
        catat("logout")
        tutup_sesi()
        del st.session_state["user"]

        flash("Anda sudah keluar.", "info")
        st.rerun()

    # ==================================================
    # 4. NOTIFIKASI PENGGUNA
    # ==================================================
    hasil_notifikasi = q(
        """
        SELECT COUNT(*) n
        FROM notif
        WHERE user_id=? AND dibaca=0
        """,
        (u["id"],)
    )

    jumlah_notifikasi = (
        hasil_notifikasi[0]["n"]
        if hasil_notifikasi
        else 0
    )

    # ==================================================
    # 5. IDENTITAS PENGGUNA
    # ==================================================
    st.empty()

    # ==================================================
    # 6. PENGARAHAN HALAMAN BERDASARKAN ROLE
    # ==================================================
    halaman_role = {
        "penjahit": penjahit,
        "pelanggan": pelanggan,
        "admin": admin
    }

    halaman_aktif = halaman_role.get(u["role"])

    if halaman_aktif:
        halaman_aktif()

    
    # Refresh otomatis hanya untuk pengguna yang sudah login.
    # Dihindari pada halaman/form input agar isian tidak terganggu.
    _halaman_aktif = (
        _qp_get("page")
        or st.session_state.get(f"_nav_{u['role']}", "")
    )

    _halaman_form = {
        "Buat Pesanan", "Ukuran saya", "Akun Saya", "Akun",
        "Backup & Restore", "Biaya & Perubahan", "Pesanan",
        "Pesanan Masuk", "Pembayaran & Nota", "Pelanggan & Ukuran",
        "Bantuan & Revisi", "Laporan"
    }

    if st_autorefresh is not None and _halaman_aktif not in _halaman_form:
        st_autorefresh(
            interval=5000 if u["role"] != "admin" else 12000,
            key=f"auto_refresh_{u['role']}"
        )
    elif st_autorefresh is None:
        st.sidebar.caption(
            "Auto-refresh belum aktif. Pasang paket streamlit-autorefresh untuk pembaruan otomatis."
        )
