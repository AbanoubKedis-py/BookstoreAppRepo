
# this file will contain utility functions

def get_user_ip_function (request):
        """
        Ths main use of this method is to give back the ip from the request

        Args:
            request (string): take the request form the page

        Returns:
            list : return a list of two value, the first one the the user ip and the second it a boolean value that tell if the user is a host or client 
        """
        get_user_ip = request.META.get('HTTP_X_FORWARDED_FOR')
          # get the clint ip
        if get_user_ip:
            # filter the ip address
            get_user_ip = get_user_ip.split(",")[0] 
            return [get_user_ip, True]
        # get host ip (in development mode)
        else:
            get_user_ip = request.META.get('REMOTE_ADDR')
            return [get_user_ip, False] 
        
        
        