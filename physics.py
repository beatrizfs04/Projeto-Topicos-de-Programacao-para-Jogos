import pygame

class AABB:
    
    def __init__(self, x, y, width, height):
        self.min_x = x
        self.min_y = y
        self.max_x = x + width
        self.max_y = y + height

class Physics:


    @staticmethod
    def get_aabb(rect):
        return AABB(rect.x, rect.y, rect.width, rect.height)

    @staticmethod
    def check_collision(rect_a, rect_b):

        a_min_x = rect_a.left
        a_min_y = rect_a.top
        a_max_x = rect_a.right
        a_max_y = rect_a.bottom

        b_min_x = rect_b.left
        b_min_y = rect_b.top
        b_max_x = rect_b.right
        b_max_y = rect_b.bottom
        
        d1x = b_min_x - a_max_x 
        
        d1y = b_min_y - a_max_y
        
        d2x = a_min_x - b_max_x
        
        d2y = a_min_y - b_max_y
        if d1x >= 0 or d1y >= 0 or d2x >= 0 or d2y >= 0:
            return False
            
        return True