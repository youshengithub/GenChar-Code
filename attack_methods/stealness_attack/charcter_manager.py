import string
similar_char={'a': [  'ａ', '𝐚', '𝑎', '𝒂', '𝒶', '𝓪', '𝔞',  '𝖆', '𝖺', '𝗮', '𝘢', '𝙖', '𝚊', 'ɑ', 'α', '𝛂', '𝛼', '𝜶', '𝝰', '𝞪', 'а'],
'b': ['ъ', 'ꙑ', '𝐛', '𝑏', '𝒃', '𝒷', '𝓫', '𝔟',  '𝖇', '𝖻', '𝗯', '𝘣', '𝙗', '𝚋', 'Ƅ', 'Ь', 'Ꮟ', 'ᑲ', 'ᖯ', 'ɓ', ],
'c': [ 'ｃ', 'ⅽ', '𝐜', '𝑐', '𝒄', '𝒸', '𝓬', '𝔠',  '𝖈', '𝖼', '𝗰', '𝘤', '𝙘', '𝚌', 'ᴄ', 'ϲ', 'ⲥ', 'с', 'ꮯ', '𐐽' ],
'd': [ 'ⅾ', 'ⅆ', '𝐝', '𝑑', '𝒅', '𝒹', '𝓭',   '𝖽', '𝗱', '𝘥', '𝙙', '𝚍', 'ԁ', 'Ꮷ', 'ᑯ', 'ꓒ', 'ɗ' ],
'e': [  '℮', 'ｅ', 'ℯ', 'ⅇ', '𝐞', '𝑒', '𝒆', '𝓮', '𝔢', '𝕖', '𝖊', '𝖾', '𝗲', '𝘦', '𝙚', '𝚎', 'ꬲ', 'е', 'ҽ'],
'f': [ '𝐟', '𝑓', '𝒇', '𝔣', '𝕗', '𝖋', '𝖿', '𝗳', '𝘧', '𝙛', '𝚏', 'ꬵ', 'ꞙ',  'ẝ', 'ք', 'ƒ', ],
'g': [ 'ｇ', 'ℊ', '𝐠', '𝑔', '𝒈', '𝓰', '𝔤',  '𝖌', '𝗀', '𝗴', '𝘨', '𝙜', '𝚐', 'ɡ',  'ց', 'ǥ'],
'h': [ 'ｈ', 'ℎ', '𝐡', '𝒉', '𝒽', '𝓱', '𝔥',  '𝗁', '𝗵', '𝘩', '𝙝', '𝚑', 'һ', 'հ', 'Ꮒ'],
'i': ['ｉ', 'ⅰ', 'ℹ', 'ⅈ', '𝐢', '𝑖', '𝒊', '𝒾', '𝓲', '𝔦', '𝕚', '𝖎', '𝗂', '𝗶', '𝘪', '𝙞', '𝚒', 'ı', '𝚤', 'ɪ', 'і', 'ꙇ', 'ӏ', 'ꭵ', 'Ꭵ', ],
'j': [ 'ｊ', 'ⅉ', '𝐣', '𝑗', '𝒋', '𝒿', '𝓳', '𝔧', '𝕛', '𝖏', '𝗃', '𝗷', '𝘫', '𝙟', '𝚓', 'ϳ', 'ј', 'ɉ'],
'k': [ '𝐤', '𝑘', '𝒌', '𝓀', '𝓴', '𝕜', '𝖐', '𝗄', '𝗸', '𝘬', '𝙠', '𝚔', 'ƙ'],
'l': [  '׀', '|', '∣', '￨', '1', '', '𐌠', '𝟏', '𝟙', '𝟣', '𝟭', '𝟷', 'I', 'Ｉ', 'Ⅰ', '𝐈', '𝐼', '𝑰', '𝓘', '𝕀',  '𝖨', '𝗜', '𝘐', '𝙄', '𝙸', 'Ɩ', 'ｌ', 'ⅼ', 'ℓ', '𝐥', '𝑙', '𝒍', '𝓁', '𝓵', '𝔩', '𝕝', '𝖑', '𝗅', '𝗹', '𝘭', '𝙡', '𝚕', 'ǀ', 'Ι', '𝚰', '𝛪', '𝜤', '𝝞', '𝞘', 'Ⲓ', 'І', 'Ӏ', 'ו', 'ן', 'ا', 'ﺎ', 'ﺍ', 'ߊ', 'ⵏ', 'ᛁ', 'ꓲ', '𖼨', '𐊊', '𐌉', 'ƚ', 'ɫ',  '🄂'],
'm': [ '𑣣', 'm', 'ⅿ', '𝐦', '𝑚', '𝒎', '𝓂', '𝓶', '𝔪',  '𝖒', '𝗆', '𝗺', '𝘮', '𝙢', '𝚖', '𑜀', '₥', 'ɱ', 'ᵯ'],
'n': [ '𝐧', '𝑛', '𝒏', '𝓃', '𝓷', '𝔫', '𝕟', '𝖓', '𝗇', '𝗻', '𝘯', '𝙣', '𝚗', 'ո', 'ռ'  ],
'o': ['०', '੦', '૦', '௦', '౦', '೦', '൦', '๐', '໐', '၀', '٥', '۵', 'ｏ', 'ℴ', '𝐨', '𝑜', '𝒐', '𝖔', '𝗈', '𝗼', '𝘰', '𝙤', '𝚘', 'ᴏ', 'ᴑ', 'ꬽ', 'ο', '𝛐', '𝜊', '𝝄', '𝝾', '𝞸', 'σ', '𝛔', '𝜎', '𝝈', '𝞂', '𝞼', 'ⲟ', 'о', 'ჿ', 'օ', 'ഠ', 'ဝ', '𐓪', '𑣈', '𑣗', '𐐬', ],
'p': [ '⍴', 'ｐ', '𝐩', '𝑝', '𝒑', '𝔭', '𝗉', '𝗽', '𝘱', '𝙥', '𝚙', 'ρ', '𝛒', '𝜌',  '𝝆', '𝞀', '𝞺', '𝟈', 'ⲣ', 'р', ],
'q': ['𝐪', '𝑞', '𝒒', '𝓆', '𝓺', '𝔮', '𝕢', '𝖖', '𝗊', '𝗾', '𝘲', '𝙦', '𝚚', 'ԛ', 'գ', 'զ'],
'r': ['𝐫', '𝑟', '𝒓', '𝓇', '𝓻', '𝔯', '𝕣', '𝖗', '𝗋', '𝗿', '𝘳', '𝙧', '𝚛', 'ꭇ', 'ꭈ', 'ᴦ', 'ⲅ', 'г', 'ꮁ' ],
's': ['𝐬', '𝑠', '𝒔', '𝓈', '𝓼', '𝔰', '𝕤', '𝖘', '𝗌', '𝘀', '𝘴', '𝙨', '𝚜', 'ꜱ', 'ƽ', 'ѕ', 'ꮪ', '𑣁', '𐑈'],
't': [ '𝐭', '𝑡', '𝒕', '𝓉', '𝓽', '𝔱', '𝕥', '𝖙', '𝗍', '𝘁', '𝘵', '𝙩', '𝚝' ],
'u': ['𝐮', '𝑢', '𝒖', '𝓊', '𝓾', '𝔲', '𝕦', '𝖚', '𝗎', '𝘂', '𝘶', '𝙪', '𝚞', 'ꞟ', 'ᴜ', 'ꭎ', 'ꭒ', 'ʋ', 'υ', '𝛖', '𝜐', '𝝊', '𝞄', '𝞾', 'ս', '𐓶', '𑣘'],
'v': [ '∨', '⋁', 'ｖ', 'ⅴ', '𝐯', '𝑣', '𝒗', '𝓋', '𝓿', '𝕧', '𝖛', '𝗏', '𝘃', '𝘷', '𝙫', '𝚟', 'ᴠ', 'ν', '𝛎', '𝜈', '𝝂', '𝝼', '𝞶', 'ѵ', 'ט', '𑜆', 'ꮩ', '𑣀'],
'w': [ 'ɯ', '𝐰', '𝑤', '𝒘', '𝓌', '𝔀', '𝔴', '𝕨', '𝖜', '𝗐', '𝘄', '𝘸', '𝙬', '𝚠', 'ᴡ', 'ѡ', 'ԝ', 'ա', '𑜊', '𑜎', '𑜏', 'ꮃ'],
'x': [  '᙮', '×', '⤫', '⤬', '⨯', 'ｘ', 'ⅹ', '𝐱', '𝑥', '𝒙', '𝓍', '𝔁', '𝔵', '𝕩', '𝖝', '𝗑', '𝘅', '𝘹', '𝙭', '𝚡', 'х'],
'y': [  'ɣ', 'ᶌ', 'ｙ', '𝐲', '𝑦', '𝒚', '𝓎', '𝔂', '𝔶', '𝕪', '𝖞', '𝗒', '𝘆', '𝘺', '𝙮', '𝚢', 'ʏ', 'ỿ', 'ꭚ', 'γ', 'ℽ', '𝛄', '𝛾', '𝜸', '𝝲', '𝞬', 'у', 'ү'],
'z': ['𝐳', '𝑧', '𝒛', '𝓏', '𝔃', '𝔷', '𝕫', '𝖟', '𝗓', '𝘇', '𝘻', '𝙯', '𝚣', 'ᴢ', 'ꮓ', '𑣄'], 
'0': ['O'],
'1': ['l'],
'2': ['𝟐', '𝟤', '𝟮', '𝟸',   'Ƨ', 'Ϩ', 'Ꙅ', 'ᒿ',  'ƻ', '🄃', '⒉'],
'3': [ '𝟑',  '𝟥', '𝟯', '𝟹',  'Ɜ', 'Ȝ', 'Ʒ', 'Ꝫ', 'Ⳍ', 'З', 'Ӡ', '𖼻',],
'4': [ '𝟒',  '𝟦', '𝟰', '𝟺',  'Ꮞ', '𑢯', '🄅', '⒋'],
'5': [ '𝟧', '𝟱', '𝟻',  'Ƽ', '𑢻', '🄆', '⒌'],
'6': ['𝟔', '𝟨', '𝟲', '𝟼',  'б', 'Ꮾ', '𑣕', '🄇', '⒍', ],
'7': [ '𝟕', '𝟟', '𝟩', '𝟳', '𝟽',  '𐓒', '🄈', '⒎'],
'8': [ '৪', '੪', '𞣋', '𝟖',  '𝟪', '𝟴', '𝟾',  'ȣ', 'Ȣ', '𐌚', '🄉', '⒏'],
'9': [ '𝟗', '𝟫', '𝟵', '𝟿',  'Ꝯ',  '𑣌',  '𑣖', '🄊', '⒐'],
',': ['؍', '٫', '‚', '¸', 'ꓹ', 'ꓻ'],
'.': [ '․'],
'?': [ 'ʔ', 'Ɂ', 'ॽ'],
'&':['&'],
'(': ['(', '⦅', '⦆', '⦇', '⦈', '⦉', '⦊', '⦋', '⦌', '⦍'],
')': [')', '⦏', '⦐', '⦑', '⦒', '⦓', '⦔', '⦕', '⦖', '⦗'],
'\'': ['\'', '‘', '’', '‚', '‛', 'ꞌ', 'Ɥ', 'ꞎ', 'ꞏ'],
'\"': ['\"', '“', '”', '„', '〝', '〞', 'ꞌꞌ', 'ꞎꞏ'],
}
placehoder='\u2588'
class char_manager:
    def __init__(self,enable_user,enable_hacker) -> None:
        self.enable_user=enable_user
        self.enable_hacker=enable_hacker
        #不能都为false
        if not self.enable_user and not self.enable_hacker:
            raise ValueError("enable_user and enable_hacker cannot be both False")
        self.KEYBOARD_LAYOUT = [
            [('q', 'Q'), ('w', 'W'), ('e', 'E'), ('r', 'R'), ('t', 'T'), ('y', 'Y'), ('u', 'U'), ('i', 'I'), ('o', 'O'), ('p', 'P')],
            [('a', 'A'), ('s', 'S'), ('d', 'D'), ('f', 'F'), ('g', 'G'), ('h', 'H'), ('j', 'J'), ('k', 'K'), ('l', 'L'), (';', ':')],
            [('z', 'Z'), ('x', 'X'), ('c', 'C'), ('v', 'V'), ('b', 'B'), ('n', 'N'), ('m', 'M'), (',', '<'), ('.', '>'), ('/', '?')]
        ]
        self.cahce={}
    def find_key_position(self,key, layout):
        for row_idx, row in enumerate(layout):
            for col_idx, (base_char, shift_char) in enumerate(row):
                if key == base_char or key == shift_char:
                    return (row_idx, col_idx), [base_char, shift_char]
        return None
    def get_surrounding_keys(self,key, layout, visually_similar=None):

        position_result = self.find_key_position(key, layout)
        if not position_result:
            return [' ']  # 如果找不到字符，返回空列表
        position, possible_chars = position_result
        row, col = position
        surrounding_keys = set(possible_chars)  # 使用集合避免重复
        directions = [(-1, -1), (-1, 0), (-1, 1),
                    (0, -1),          (0, 1),
                    (1, -1),  (1, 0), (1, 1)]
        for dr, dc in directions:
            new_row, new_col = row + dr, col + dc
            if 0 <= new_row < len(layout) and 0 <= new_col < len(layout[new_row]):
                surrounding_keys.update(layout[new_row][new_col])
        
        # 如果提供了视觉相似字符映射，则加入相似字符
        if visually_similar and key in visually_similar:
            surrounding_keys.update(visually_similar[key])
        
        return list(surrounding_keys)
    def find_subsitute_char(self,target_key,forward_char=None,backward_char=None):
        #判断是否是 数字 符号或者字母
        if target_key in self.cahce:
            return self.cahce[target_key]
        return_set=set()
        type=None
        if target_key.isdigit():
            type="digit"
        if target_key.isalpha():
            type="alpha"
        if target_key in string.punctuation:
            type="punctuation"
        if target_key in string.whitespace:
            type="whitespace"
        if target_key == '\u2588':
            type="block"

        if self.enable_hacker:
            return_set.update('\u2588')
            if type=="alpha" or type == "punctuation":
                return_set.update(self.get_surrounding_keys(target_key, self.KEYBOARD_LAYOUT))
            if type=="block":
                if forward_char:
                    return_set.update(forward_char)
                if backward_char:
                    return_set.update(backward_char)
                    
            if type=="digit" or type=="alpha" or type == "punctuation":
                return_set.update(similar_char.get(target_key, []))
            if type=="block" or type=="whitespace":
                return_set.update(list(string.punctuation))
                
        if self.enable_user:
            return_set.update('\u2588')
            if type=="alpha" or type == "punctuation":
                return_set.update(self.get_surrounding_keys(target_key, self.KEYBOARD_LAYOUT))
            if type=="block":
                if forward_char:
                    return_set.update(forward_char)
                if backward_char:
                    return_set.update(backward_char)
        if return_set==set():
            raise ValueError(f"target_key:{target_key} not in the cahce")

        self.cahce[target_key]=return_set

        return return_set
if __name__=="__main__":
    cm=char_manager(True,True)
    for ch in string.ascii_letters:
        print(ch,cm.find_subsitute_char(ch.lower()))
    for ch in string.digits:
        print(ch,cm.find_subsitute_char(ch))
    print(' ',cm.find_subsitute_char(' '))
    print('?',cm.find_subsitute_char('?'))
    print('.',cm.find_subsitute_char('.'))
    print(',',cm.find_subsitute_char(','))
    print('\u2588',cm.find_subsitute_char('\u2588'))