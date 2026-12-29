"""
商品收藏模块数据库操作
"""

import pymysql

from config import DB_CONFIG


def get_favorite(user_id, goods_id):
    """
    查询指定用户对指定商品的收藏记录。

    返回字典；没有记录时返回 None。
    """
    sql = """
        SELECT favorite_id, user_id, goods_id, create_time
        FROM tb_newbee_mall_user_favorite
        WHERE user_id = %s
          AND goods_id = %s
        LIMIT 1
    """

    with pymysql.connect(**DB_CONFIG) as connection:
        with connection.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(sql, (user_id, goods_id))
            return cursor.fetchone()


def count_favorite(user_id, goods_id):
    """统计指定用户对指定商品的收藏记录数。"""
    sql = """
        SELECT COUNT(*) AS total
        FROM tb_newbee_mall_user_favorite
        WHERE user_id = %s
          AND goods_id = %s
    """

    with pymysql.connect(**DB_CONFIG) as connection:
        with connection.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(sql, (user_id, goods_id))
            result = cursor.fetchone()
            return result["total"]


def delete_favorite(user_id, goods_id):
    """物理删除指定用户对指定商品的收藏记录，用于测试数据清理。"""
    sql = """
        DELETE FROM tb_newbee_mall_user_favorite
        WHERE user_id = %s
          AND goods_id = %s
    """

    with pymysql.connect(**DB_CONFIG) as connection:
        with connection.cursor() as cursor:
            affected_rows = cursor.execute(sql, (user_id, goods_id))
        connection.commit()
        return affected_rows
