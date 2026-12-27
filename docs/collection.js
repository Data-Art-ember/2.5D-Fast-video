// The same order is used by the gallery and the previous / next film links.
const collection = [
  {id:'ta-xua', category:'nature', title:['Tà Xùa', 'Tà Xùa'], duration:41, source:'ta-xua',
   line:['Trên sống lưng mây', 'A Ridge Above the Clouds'], cover:'panorama', focus:72},
  {id:'hoi-an', category:'heritage', title:['Hội An', 'Hội An'], duration:60, source:'hoi-an-en', viSource:'hoi-an-vi',
   line:['Một ngày ở phố Hội', 'A Day in Hội An'], focus:52},
  {id:'boi-giua-troi', category:'pencil', title:['Bơi giữa trời', 'Swimming in the Sky'], duration:52,
   source:'boi-giua-troi-en', viSource:'boi-giua-troi-vi', cover:'sky-river', focus:55,
   line:['Hội An trên giấy · Pencil 1B và 6A', 'Hội An on paper · Pencil 1B and 6A']},
  {id:'duong-ve-mua-he', category:'pencil', title:['Đường về mùa hè', 'The Road to Summer'], duration:45,
   source:'duong-ve-mua-he-en', viSource:'duong-ve-mua-he-vi', focus:69,
   line:['Từ phố đường tàu đến bờ sông · Pencil 8A', 'From the crossing to the river · Pencil 8A']},
  {id:'hue', category:'heritage', title:['Kinh thành Huế', 'Huế Imperial City'], duration:40, source:'hue',
   line:['Dưới mưa thành Huế', 'Huế in the Rain'], focus:67},
  {id:'rice', category:'nature', title:['Mùa vàng', 'Golden Harvest'], duration:20, source:'rice-terraces',
   line:['Ruộng bậc thang', 'The rice terraces']},
  {id:'fansipan', category:'heritage', title:['Fansipan', 'Fansipan'], duration:41, source:'fansipan',
   line:['Một sớm trên mây', 'A Morning Above the Clouds'], cover:'temple', focus:63},
  {id:'tombs', category:'heritage', title:['Bảy lăng Huế', 'Seven Royal Tombs'], duration:60, source:'tombs',
   line:['Một ngày qua bảy lăng Huế', 'A day among the royal tombs of Huế'], cover:'pond'},
  {id:'cave', category:'nature', title:['Sơn Đoòng', 'Sơn Đoòng Cave'], duration:20, source:'son-doong',
   line:['Từ lòng hang ra ánh sáng', 'Into the light']},
  {id:'poetry', category:'nature', title:['Việt Nam trong thơ','Vietnam in Verse'], duration:42, source:'poetry',
   line:['Sáu bức tranh miền quê','Six paintings of rural Vietnam']},
  {id:'bridge', category:'heritage', title:['Cầu Vàng', 'Golden Bridge'], duration:15, source:'golden-bridge',
   line:['Đà Nẵng trong nắng sớm', 'First light in Đà Nẵng']},
  {id:'lake', category:'heritage', title:['Hồ Gươm', 'Hoàn Kiếm Lake'], duration:20, source:'hoan-kiem-lake',
   line:['Một thoáng Hà Nội', 'A moment in Hà Nội']},
  {id:'trang-an', category:'nature', title:['Tràng An', 'Tràng An'], duration:15, source:'trang-an',
   line:['Theo dòng nước Ninh Bình', 'Along the river in Ninh Bình']},
  {id:'making', category:'studio', title:['Hậu trường Fansipan', 'Making Fansipan'], duration:90, source:'fansipan-en', viSource:'fansipan-vi',
   line:['Từ bảy bức ảnh đến một bộ phim', 'From seven stills to a short film']},
  {id:'workshop', category:'studio', title:['Phía sau chuyển động', 'Inside the Motion'], duration:90, source:'intro-en',
   line:['Bốn phong cảnh, bốn cách dựng', 'Four landscapes, four approaches']}
]
const pad = n => String(n).padStart(2,'0')
const stamp = seconds => pad(Math.floor(seconds/60))+':'+pad(seconds%60)
const findFilm = id => collection.find(f => f.id===id)
