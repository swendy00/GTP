"""
Title: GTP报文定义
Author: 覃永达
Date: 2025/12/13
Desc: 根据产品资料对报文的定义，在此归类，便于后续使用
注意GTP报文是小端格式
"""
from crc.crc_check import get_crc_gtp


class GTPHeader:
    """GTP报文中的Header"""
    # Version, 1 byte (5)
    Version = "00"
    # Length, 2 bytes (6 ~ 7), Header & CRC8 & Payload & CRC32 的长度
    Length = ""
    # Type, 1 byte (8)
    Type = "03"
    # FC, 1 byte (9)
    FC = "04"
    # Seq, 2 bytes (10 ~ 11)
    Seq = "0000"


class CLI:
    """GTP报文中的Payload, 也称为CLI"""
    # Start, 2 bytes (1 ~ 2)
    Start = "2323"
    # ModuleID, 2 bytes (3 ~ 4)
    ModuleID = ""
    # CRC, 2 bytes (5 ~ 6)
    CRC = ""
    # MessageID, 2 bytes (7 ~ 8)
    MessageID = ""
    # ATR(Ack,Type,Reserved), 1 byte (9)
    ATR = ""
    # Result, 1 byte (10)
    Result = "00"
    # Length, 2 bytes (11 ~ 12), 消息 payload 的长度
    Length = ""
    # SN, 2 bytes (13 ~ 14), 消息序号，每发一条消息序号+1
    SN = ""
    # Payload, N bytes, Payload数据
    Payload = ""
    # Tail, 2 bytes, 固定结束字符
    Tail = "4040"


class GTP:
    """GTP报文格式"""
    # Preamble, 4 bytes(1 ~ 4)
    Preamble = "D0D2C5C2"
    # Header, 7 bytes(5 ~ 11)
    Header = GTPHeader()
    # CRC8, 1 byte (12), 计算Header的CRC8
    CRC8 = ""
    # CLI(Payload), N bytes(13 ~ 12+N)，具体字节数根据具体模块等情况而定, N >= 1
    CLI = CLI()
    # CRC32, 4 bytes(12+N+1 ~ 12+N+4), 计算Header & CRC8 & Payload的CRC32
    CRC32 = ""


class Ret:
    def __init__(self):
        self.result = False
        self.message = ""


def update_byte_order(data, reverse=False):
    """
    重新设置data的字节序.
    :param data: list, 待处理的字节数据
    :param reverse: bool, 是否需要翻转字节(变成小端字节序)
    :return: list
    """
    if not isinstance(data, list):
        return [data]
    if not reverse:
        return data
    return list(reversed(data))


def int2hex(num: int, dest_len=-1):
    """
    int 转换成 hex, 指定保留位数, 如果保留位数不足则用0补位
    :param num: int, 待转换的int数据
    :param dest_len: 保留长度, -1 表示不关注.
    :return: str
    """
    hex_data = hex(num)[2:]
    # 用0补充长度
    if dest_len > 0:
        addition = dest_len - len(hex_data)
        if addition > 0:
            hex_data = "0" * addition + hex_data
    return hex_data


def str_to_byte_list(data: str):
    """字符串转换成字节列表, 每两个连续的字符当作一个字节"""
    return [data[i: i + 2] for i in range(0, len(data), 2)]


class GTPParser:
    """解析GTP协议报文"""

    def __init__(self, buffer: str, buffer_type="req", byte_order="little"):
        """
        初始化
        :param buffer: str, GTP报文
        :param buffer_type: str, buffer 报文类型: 'req' | 'rsp'. req表示请求报文, rsp表示响应报文
               请求与响应报文中Payload的CRC校验不一样
        :param byte_order: str, buffer当前的字节序, "little" | "big"
        """
        # GTP原始报文
        self.buffer = ""
        self.buffer_type = buffer_type
        # GTP原始报文, 按照字节拆分成字符串
        self.bytes_list = []
        self.update_buffer(buffer)
        self.byte_order = byte_order

        self.gtp = GTP()
        # self.header = GTPHeader()
        # self.cli = CLI()

    def update_buffer(self, buffer: str):
        self.buffer = buffer.upper().strip()
        self.bytes_list = str_to_byte_list(self.buffer)

    def check_buffer(self):
        """检查报文基础格式(字符合法&满足基本协议长度)"""
        if not self.buffer:
            return False, "报文为空!"
        # 只允许含有字母和数字
        if not self.buffer.isalnum():
            return False, "报文内容含有非法字符!"
        # 报文字符数量必须是双数(以字节为单位, 一个字节含有两个字符)
        if not self.buffer or len(self.buffer) % 2 != 0:
            return False, "报文格式异常, 字符数量应当为双数!"
        # 字节个数不得小于(Preamble<4> + Header<7> + CRC8<1> + CLI<16> + CRC32<4> )
        less_len = 32
        bytes_num = len(self.buffer) // 2
        if bytes_num < less_len:
            return False, f"报文格式异常, 字节数量小于最低限度{less_len}, 实际是:{bytes_num}"

        return True, "buffer is OK!"

    def to_little_order(self, data):
        """
        排列字节序. (如果本身是little, 则无需转换)
        :param data: list, 待处理的字节数据
        :return: str
        """
        reverse = False if self.byte_order == "little" else True
        ret = update_byte_order(data, reverse)
        return ''.join(ret)

    def unpack_gtp(self):
        """解析GTP报文"""
        ret, data = self.check_buffer()
        if not ret:
            return False, data
        self.gtp.Preamble = self.to_little_order(self.bytes_list[0:4])
        header = self.to_little_order(self.bytes_list[4:11])
        ret, data = self.unpack_gtp_header(header)
        if not ret:
            return False, data
        self.gtp.CRC8 = self.to_little_order(self.bytes_list[11])
        cli = self.to_little_order(self.bytes_list[12:-4])
        ret, data = self.unpack_gtp_cli(cli)
        if not ret:
            return False, data
        self.gtp.CRC32 = self.to_little_order(self.bytes_list[-4:])

        return True, self.gtp

    def unpack_gtp_header(self, header: str):
        """
        解析GTP报文中的Header
        :param header: header 报文
        :return:
        """
        header = header.upper().strip()
        if not header:
            return False, f"header 值异常: {header}"
        bytes_list = str_to_byte_list(header)
        self.gtp.Header.Version = self.to_little_order(bytes_list[0])
        self.gtp.Header.Length = self.to_little_order(bytes_list[1:3])
        self.gtp.Header.Type = self.to_little_order(bytes_list[3])
        self.gtp.Header.FC = self.to_little_order(bytes_list[4])
        self.gtp.Header.Seq = self.to_little_order(bytes_list[5:])

        return True, self.gtp.Header

    def unpack_gtp_cli(self, cli: str):
        """
        解析GTP报文中的CLI
        :param cli: str, CLI报文
        :return:
        """
        cli = cli.upper().strip()
        if not cli:
            return False, f"cli 值异常: {cli}"
        bytes_list = str_to_byte_list(cli)
        self.gtp.CLI.Start = self.to_little_order(bytes_list[0:2])
        self.gtp.CLI.ModuleID = self.to_little_order(bytes_list[2:4])
        self.gtp.CLI.CRC = self.to_little_order(bytes_list[4:6])
        self.gtp.CLI.MessageID = self.to_little_order(bytes_list[6:8])
        self.gtp.CLI.ATR = self.to_little_order(bytes_list[8])
        self.gtp.CLI.Result = self.to_little_order(bytes_list[9])
        self.gtp.CLI.Length = self.to_little_order(bytes_list[10:12])
        self.gtp.CLI.SN = self.to_little_order(bytes_list[12:14])
        self.gtp.CLI.Payload = self.to_little_order(bytes_list[14:-2])
        self.gtp.CLI.Tail = self.to_little_order(bytes_list[-2:])

        return True, self.gtp.CLI

    def verify_data_integrity(self):
        """校验数据的完整性; 通过校验GTP数据里面的3个CRC值"""
        # check crc8
        gtp_crc8_recv = self.gtp.CRC8
        dest_bytes = self.to_little_order(self.bytes_list[4:11])
        gtp_crc8_cal = get_crc_gtp(dest_bytes, crc_type="crc8")
        if gtp_crc8_recv != gtp_crc8_cal:
            return False, f"数据验证失败, CRC8不一致! gtp_crc8_recv: {gtp_crc8_recv}, gtp_crc8_cal: {gtp_crc8_cal}"

        # check crc32
        gtp_crc32_recv = self.gtp.CRC32
        cli_bytes = self.to_little_order(self.bytes_list[12:-4])
        dest_bytes = f"{dest_bytes}{self.gtp.CRC8}{cli_bytes}"
        gtp_crc32_cal = get_crc_gtp(dest_bytes, crc_type="crc32")
        if gtp_crc32_recv != gtp_crc32_cal:
            return False, f"数据验证失败, CRC32不一致! gtp_crc32_recv: {gtp_crc32_recv}, gtp_crc32_cal: {gtp_crc32_cal}"

        # check crc (在CLI里面的CRC, 计算PayloadCRC32, 取CRC32的高4位)
        gtp_crc_recv = self.gtp.CLI.CRC
        gtp_crc32_cal = get_crc_gtp(self.gtp.CLI.Payload, crc_type="crc32")
        print(f"gtp_crc32_cal: {gtp_crc32_cal}")
        gtp_crc_cal = gtp_crc32_cal[-4:] if self.buffer_type == "rsp" else gtp_crc32_cal[:4]
        if gtp_crc_recv != gtp_crc_cal:
            return False, f"数据验证失败, CRC不一致! gtp_crc_recv: {gtp_crc_recv}, gtp_crc_cal: {gtp_crc_cal}"

        return True, "Verify CRC8/CRC32/CRC OK!"


def check_list_len(data, dest_len, cmp_type='='):
    """
    检查列表长度是否符合要求
    :param data: list, 待检测列表
    :param dest_len: int, 目标个数.dest_byte_len < 1 表示不检查长度
    :param cmp_type: 对比方式, '=' | '>' | '<' | '>=' | '<='
    :return: bool
    """
    if dest_len < 0:
        print(f"目标长度小于0, data={data}")
        return False
    # 各种类型的检查
    cmp_map = {
        '=': len(data) == dest_len,
        '>': len(data) > dest_len,
        '<': len(data) < dest_len,
        '>=': len(data) >= dest_len,
        '<=': len(data) <= dest_len
    }
    if cmp_type not in cmp_map.keys():
        print(f"cmp_type 类型错误: {cmp_type}")
        return False
    # 检查字节长度是否符合需求
    return cmp_map[cmp_type]


class GTPAssembler:
    """
    GTP报文组装。规定传入的数据带0x开头的表示原数据, 不带0x的是报文数据(小端)。
    例如: Preamble: 0xC2C5D2D0。
        如果传入的是0xC2C5D2D0，最后需要转换成小端D0D2C5C2。
        如果传入的是C2C5D2D0，直接当成已经转换好的小端数据。
    """

    def __init__(self):
        self.gtp = GTP()
        self.preamble = self.gtp.Preamble
        self.header = self.gtp.Header
        self.crc8 = self.gtp.CRC8
        self.cli = self.gtp.CLI
        self.crc32 = self.gtp.CRC32

    def reverse_byte_order(self, data, reverse=True):
        """
        排列字节序. (如果本身是little, 则无需转换)
        :param data: list, 待处理的字节数据
        :param reverse: bool, 是否需要按字节反转字符串
        :return: str
        """
        ret = update_byte_order(data, reverse)
        return ''.join(ret)

    def handle_byte_order(self, data: str, dest_byte_num=-1, cmp_type='='):
        """
        检查字节个数; 如果传入的data是0x开头的数据, 翻转字节序
        :param data: 待处理字符串
        :param dest_byte_num: 目标字节个数.dest_byte_len < 1 表示不检查长度
        :param cmp_type: 目标字节个数的对比方式, '=' | '>' | '<' | '>=' | '<='
        :return: tuple, (bool, str), bool 为True, str为正确结果; bool 为False, str为错误信息;
        """
        if cmp_type not in ('=', '>', '<', '>=', '<='):
            return False, f"cmp_type 类型错误: {cmp_type}"
        data = data.upper()
        # 去掉开头的'0X'
        bytes_data = data[2:] if data.startswith("0X") else data
        # 转换成字节列表
        bytes_list = str_to_byte_list(bytes_data)
        # 检查字节个数
        if dest_byte_num > 0 and not check_list_len(bytes_list, dest_byte_num, cmp_type):
            err_msg = f"字节个数异常：{bytes_data}->{bytes_list},实际字节数量: {len(bytes_list)} 目标: bytes_num {cmp_type} {dest_byte_num}"
            return False, err_msg
        # 转换字节序(如果传入的data是0x开头的数据, 则转换字节序)
        ret = update_byte_order(bytes_data, data.startswith("0X"))
        return True, ''.join(ret)

    def cli_assembler(self,
                      module_id: str,
                      message_id: str,
                      atr: str,
                      result: str,
                      sn: str,
                      payload: str):
        """
        组装GTP协议中的CLI报文;
        注意:如果字节以'0x'开头当作大端数据处理, 后续转换成小端数据
        :param module_id: str, ModuleID, 2个有效字节, 例如'0600' 和 '0x0006'
        :param message_id:  str, MessageID, 2个有效字节
        :param atr:  str, ATR, 表示含有ACK(1bit)、Type(3bit)和Reserved(4bit)的字节, 1个有效字节
        :param result:  str, Result, 1个有效字节
        :param sn:  str, SN, 2个有效字节
        :param payload:  str, Payload, 0或多个字节
        :return:
        """
        cli_map = {
            "ModuleID": {'data': module_id, 'dest_byte_num': 2, 'cmp_type': '='},
            "MessageID": {'data': message_id, 'dest_byte_num': 2, 'cmp_type': '='},
            "ATR": {'data': atr, 'dest_byte_num': 1, 'cmp_type': '='},
            "Result": {'data': result, 'dest_byte_num': 1, 'cmp_type': '='},
            "SN": {'data': sn, 'dest_byte_num': 2, 'cmp_type': '='},
            "Payload": {'data': payload, 'dest_byte_num': -1, 'cmp_type': '='},
        }
        # 设置数据
        for item, value in cli_map.items():
            ret, data = self.handle_byte_order(value['data'], value['dest_byte_num'], value['cmp_type'])
            if not ret:
                return False, f"{item}_{data}"
            if item == "ModuleID":
                self.gtp.CLI.ModuleID = data
            elif item == "MessageID":
                self.gtp.CLI.MessageID = data
            elif item == "ATR":
                self.gtp.CLI.ATR = data
            elif item == "Result":
                self.gtp.CLI.Result = data
            elif item == "SN":
                self.gtp.CLI.SN = data
            elif item == "Payload":
                self.gtp.CLI.Payload = data
            else:
                return False, f"{item}_此数据未处理!"
        # 设置 Payload 长度
        if not self.set_cli_payload():
            return False, "设置Payload长度失败!"
        # 计算Payload 的CRC
        payload_crc32 = get_crc_gtp(self.gtp.CLI.Payload, crc_type="crc32")
        self.gtp.CLI.CRC = payload_crc32[:4]
        # 补充首/尾
        self.gtp.CLI.Start = "2323"
        self.gtp.CLI.Tail = "4040"

        return True, "Assemble CLI OK!"

    def set_cli_payload(self, payload=None):
        """
        把Payload数据长度写入Length
        :param payload: str, payload数据
        :return: bool
        """
        if not payload:
            payload = self.gtp.CLI.Payload
        bytes_list = str_to_byte_list(payload)
        # int转换hex (不带0x)
        data = int2hex(len(bytes_list), 4)
        # hex数据转成字节列表
        bytes_list = str_to_byte_list(data)
        if len(bytes_list) != 2:
            print(f"组装CLI中的 Length失败, Length字节数量异常: {len(bytes_list)}")
            return False
        # 字节列表 反转成小端字节序
        ret = update_byte_order(bytes_list, reverse=True)
        # list转换成str
        length = ''.join(ret)
        self.gtp.CLI.Length = length

        return True

    def cli_ready(self):
        check_map = {
            # data: 数据, expected_bytes: 期望此数据的字节个数(-1表示可变长度, 不检测)
            'Start': {'data': self.gtp.CLI.Start, 'expected_bytes': 2},
            'ModuleID': {'data': self.gtp.CLI.ModuleID, 'expected_bytes': 2},
            'CRC': {'data': self.gtp.CLI.CRC, 'expected_bytes': 2},
            'MessageID': {'data': self.gtp.CLI.MessageID, 'expected_bytes': 2},
            'ATR': {'data': self.gtp.CLI.ATR, 'expected_bytes': 1},
            'Result': {'data': self.gtp.CLI.Result, 'expected_bytes': 1},
            'Length': {'data': self.gtp.CLI.Length, 'expected_bytes': 2},
            'SN': {'data': self.gtp.CLI.SN, 'expected_bytes': 2},
            'Payload': {'data': self.gtp.CLI.Payload, 'expected_bytes': -1},
            'Tail': {'data': self.gtp.CLI.Tail, 'expected_bytes': 2},
        }
        for item, value in check_map.items():
            # 检查数据是否都已经赋值, Payload可以是空字符串
            if not value['data']:
                if item != 'Payload':
                    return False, f"{item} 数据异常: {value['data']}"
                elif value != "":
                    return False, f"{item} 数据异常: {value['data']}"
            elif value['expected_bytes'] > -1 and not len(value['data']) != value['data']:
                return False, f"{item} 数据异常: {value['data']}, 期望字节数为: {value['expected_bytes']}"

        return True, "CLI data is ready!"


def demo_parser():
    buffer = 'D0D2C5C2002000030400005923230500442104000200040012000000000040401786143E'
    buffer_type = 'rsp'
    gtp_parser = GTPParser(buffer, buffer_type)
    ret, gtp = gtp_parser.unpack_gtp()
    if ret:
        print(f"Preamble: {gtp.Preamble}")
        print(f"Header: {gtp.Header}")
        print(f"CRC8: {gtp.CRC8}")
        print(f"CLI: {gtp.CLI}")
        print(f"CRC32: {gtp.CRC32}")
    print("======Header=====")
    # header = gtp_parser.unpack_gtp_header()
    header = gtp_parser.gtp.Header
    if header:
        print(f"Version: {header.Version}")
        print(f"Length: {header.Length}")
        print(f"Type: {header.Type}")
        print(f"FC: {header.FC}")
        print(f"Seq: {header.Seq}")
    print("======CLI=====")
    # cli = gtp_parser.unpack_gtp_cli()
    cli = gtp_parser.gtp.CLI
    if cli:
        print(f"Start: {cli.Start}")
        print(f"ModuleID: {cli.ModuleID}")
        print(f"CRC: {cli.CRC}")
        print(f"MessageID: {cli.MessageID}")
        print(f"ATR: {cli.ATR}")
        print(f"Result: {cli.Result}")
        print(f"Length: {cli.Length}")
        print(f"SN: {cli.SN}")
        print(f"Payload: {cli.Payload}")
        print(f"Tail: {cli.Tail}")

    print("======Verify CRC=====")
    ret, data = gtp_parser.verify_data_integrity()
    print(f"verify_data_integrity ret: {ret}, error_msg: {data}")


def demo_assembler():
    gtp_assembler = GTPAssembler()
    ret, err_msg = gtp_assembler.cli_assembler(
        module_id="0500",
        message_id="0400",
        atr="00",
        result="00",
        sn="0000",
        payload="FFFFFFFFFFFFFFFF00"
    )
    if not ret:
        print(f"cli_assembler ret: {ret}, err_msg: {err_msg}")
        return

    print(f"ModuleID: {gtp_assembler.cli.ModuleID}")
    ret, err_msg = gtp_assembler.cli_ready()
    if not ret:
        print(f"cli_ready ret: {ret}, err_msg: {err_msg}")
        return
    if ret:
        cli = gtp_assembler.cli
        print(f"Start: {cli.Start}")
        print(f"ModuleID: {cli.ModuleID}")
        print(f"CRC: {cli.CRC}")
        print(f"MessageID: {cli.MessageID}")
        print(f"ATR: {cli.ATR}")
        print(f"Result: {cli.Result}")
        print(f"Length: {cli.Length}")
        print(f"SN: {cli.SN}")
        print(f"Payload: {cli.Payload}")
        print(f"Tail: {cli.Tail}")


if __name__ == '__main__':
    demo_parser()
    # print("---" * 10)
    # demo_assembler()

    print(int('03E803E8', 16))

    # a = '57515F4254'
    # a = '46572056455253494F4E20362E312E302E3137392D52656C656173652D53444B'
    # ret = str_to_byte_list(a)
    # print(ret)
    # for i in ret:
    #     print(chr(int(i, 16)), end='')
    # 57515F4254
    print(chr(int('57', 16)))



