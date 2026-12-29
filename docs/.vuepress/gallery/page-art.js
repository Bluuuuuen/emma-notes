// One picture to a page. The section paintings are in kinds.js; a page that would otherwise repeat one
// has its own here, looked up by address. All: The Metropolitan Museum of Art, Open Access (CC0).
// A new post, category or tag shows its section's painting until it is given one of its own.
import { PAINTINGS } from './kinds.js'

const art = (img, artist, title, year, ratio) => ({ img: `/gallery/${img}.webp`, artist, title, year, ratio })

const BY_PAGE = {
  // 查词汇: long works, hung as friezes (`ratio` is width over height; the Korean screen stays on 语法词)
  'posts/BEC 商务英语': art('horse-fair', 'Rosa Bonheur', 'The Horse Fair', '1852–55', 2.09),
  'posts/Cantonese-English': art('golden-state', 'Fitz Henry Lane', 'The Golden State Entering New York Harbor', '1854', 1.83),
  'posts/idioms': art('aemilius', 'Carle Vernet', 'The Triumph of Aemilius Paulus', '1789', 3.45),
  'category/【emma】英汉对译表': art('zenobius', 'Sandro Botticelli', 'Three Miracles of Saint Zenobius', 'c. 1500'),
  // 练写作: Mary Magdalen stays on the writing formats
  'posts/memo': art('love-letter', 'Jean Honoré Fragonard', 'The Love Letter', 'early 1770s'),
  404: art('soap-bubbles', 'Thomas Couture', 'Soap Bubbles', 'c. 1859'),

  article: art('harvesters', 'Pieter Bruegel the Elder', 'The Harvesters', '1565'),
  // /category/ itself keeps Corot’s Ville-d’Avray
  'category/【emma】writing万花筒': art('curiosity', 'Gerard ter Borch', 'Curiosity', 'c. 1660–62'),
  'category/【emma】worlde-小游戏': art('boating', 'Edouard Manet', 'Boating', '1874'),
  'category/电影推荐': PAINTINGS.shows,
  timeline: art('haystacks', 'Jean-François Millet', 'Haystacks: Autumn', 'c. 1874'),

  tag: art('apples', 'Paul Cézanne', 'Still Life with Apples and a Pot of Primroses', 'c. 1890'),
  'tag/cantonese': art('chinese-vase', 'William Merritt Chase', 'Pink Azalea, Chinese Vase', '1880–90'),
  'tag/舶来词': art('piazza', 'Canaletto', 'Piazza San Marco', 'late 1720s'),
  'tag/idioms': art('fortune-teller', 'Georges de La Tour', 'The Fortune-Teller', 'probably 1630s'),
  'tag/英汉对译': art('parrot', 'Edouard Manet', 'Young Lady in 1866', '1866'),
  'tag/语法': art('aristotle', 'Rembrandt', 'Aristotle with a Bust of Homer', '1653'),
  'tag/词汇': art('vermeer-study', 'Johannes Vermeer', 'Study of a Young Woman', 'c. 1665–67'),
  'tag/商务英语': art('wedigh', 'Hans Holbein the Younger', 'Hermann von Wedigh III', '1532'),
  'tag/writing': art('longhi', 'Pietro Longhi', 'The Letter', '1746'),
  'tag/写作': art('lavoisier', 'Jacques Louis David', 'Antoine Laurent Lavoisier and His Wife', '1788'),
  'tag/备忘录': art('quill', 'Pieter Claesz', 'Still Life with a Skull and a Writing Quill', '1628'),
  'tag/游戏': art('card-players', 'Paul Cézanne', 'The Card Players', '1890–92'),
  'tag/movies': art('sideshow', 'Georges Seurat', 'Circus Sideshow', '1887–88'),
  'tag/美剧': art('oxbow', 'Thomas Cole', 'View from Mount Holyoke (The Oxbow)', '1836'),
  'tag/英剧': art('salisbury', 'John Constable', 'Salisbury Cathedral from the Bishop’s Grounds', 'c. 1825'),
  'tag/喜剧': art('comedians', 'Antoine Watteau', 'The French Comedians', 'c. 1720'),
  'tag/老友记': art('charpentier', 'Auguste Renoir', 'Madame Georges Charpentier and Her Children', '1878'),
  'tag/历史': art('delaware', 'Emanuel Leutze', 'Washington Crossing the Delaware', '1851'),
  'tag/史诗': art('sabines', 'Nicolas Poussin', 'The Abduction of the Sabine Women', 'probably 1633–34'),
  'tag/罗马': art('campagna', 'Claude Lorrain', 'Pastoral Landscape: The Roman Campagna', 'c. 1639'),
  'tag/佛罗伦萨': art('bronzino', 'Bronzino', 'Portrait of a Young Man', '1530s'),
  'tag/文艺复兴': art('mantegna', 'Andrea Mantegna', 'The Adoration of the Shepherds', 'shortly after 1450'),
  'tag/权谋': art('socrates', 'Jacques Louis David', 'The Death of Socrates', '1787'),
  'tag/宫廷': art('comtesse', 'Elisabeth Louise Vigée Le Brun', 'Comtesse de la Châtre', '1789'),
  'tag/都铎王朝': art('lady-lee', 'Hans Holbein the Younger', 'Lady Lee (Margaret Wyatt)', 'early 1540s'),
}

// '/tag/%E7%BD%97%E9%A9%AC/' and '/posts/idioms.html' are looked up as 'tag/罗马' and 'posts/idioms'
export const ownArt = (path) => BY_PAGE[decodeURIComponent(path).replace(/^\/|\.html$|\/(index\.html)?$/g, '')]
